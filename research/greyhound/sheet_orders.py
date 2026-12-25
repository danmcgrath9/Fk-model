"""The band sheet in few orders (25 Dec 2026, after the founder passed on what the thoroughbred side learned: BetMatic hands
a race's Market Open orders to the bot one at a time, so a race of 25 is still being worked when the price has moved, and an
order whose ceiling is under the price is tried again every second for a minute and a half).

The band sheet (topaz_sheet) gives a dog a stake at each of 27 price bands, one order a band. Here the same stakes are told
in one, two or three NESTED orders a dog, "this much from $a to $b, this much more from $c to $d inside it", and a race's
orders are the few that carry the most value. Nested orders cannot double a bet the way bands can: when the price drops
from one band to the next, the lower band's order fires on top of the one already on, while a nested order is already on.

  w       the chance TAB's first price lands in each band: the TAB-open model's price for the dog, times how far TAB's
          first prices have landed from it (miss, by the size of the price)
  value   a quarter-Kelly stake s at price x is worth, in growth, w (x - 1) (2 s c - c^2) when c is staked: the most at
          c = s, nothing at c = 0, a loss past 2 s. So the best orders are a weighted least-squares fit of the band stakes

Pure arithmetic on arrays: nothing here reads a file or prints.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

MISS_EDGES = (3.0, 6.0, 12.0)                # the size of the predicted price: under $3, $3 to $6, $6 to $12, over
# log(TAB's first price / the predicted price) at every 20th of the way from the least to the most, a row a bucket: Test 135,
# Victoria, Feb 2025 to Aug 2026 (gh topaz run 51683607144). What the live sheet weighs a price by
MISS = np.array([
    [-0.755, -0.330, -0.263, -0.216, -0.178, -0.142, -0.111, -0.084, -0.056, -0.027, 0.000, 0.026, 0.054, 0.085, 0.117, 0.155,
     0.199, 0.255, 0.328, 0.445, 2.202],
    [-1.169, -0.468, -0.369, -0.301, -0.244, -0.194, -0.153, -0.111, -0.069, -0.031, 0.009, 0.049, 0.091, 0.135, 0.180, 0.231,
     0.289, 0.359, 0.457, 0.599, 1.800],
    [-1.521, -0.554, -0.429, -0.340, -0.271, -0.209, -0.151, -0.100, -0.047, 0.001, 0.048, 0.096, 0.143, 0.194, 0.249, 0.309,
     0.374, 0.449, 0.541, 0.690, 2.384],
    [-2.486, -0.589, -0.434, -0.333, -0.257, -0.192, -0.134, -0.082, -0.027, 0.022, 0.069, 0.118, 0.167, 0.219, 0.275, 0.336,
     0.401, 0.481, 0.592, 0.758, 1.916]])
A_DOG, A_RACE, STEP = 4, 8, 0.1             # the small sheet: orders a dog, orders a race, stakes in tenths of a unit ($5 at $50)


def cents(grid: np.ndarray) -> tuple:
    """(lowest price, highest price) of each band in dollars to the cent, as topaz_sheet.bands writes them."""
    c = np.array([math.ceil(round(v * 100, 6)) / 100 for v in grid])
    return c[:-1], np.round(c[1:] - 0.01, 2)


def bucket(pred: np.ndarray) -> np.ndarray:
    return np.searchsorted(MISS_EDGES, np.nan_to_num(np.asarray(pred, float), nan=99.0), side="right")


def misses(pred: np.ndarray, first: np.ndarray, points: int = 201) -> np.ndarray:
    """log(TAB's first price / the predicted price) at `points` even quantiles, one row a bucket."""
    with np.errstate(divide="ignore", invalid="ignore"):
        m = np.log(np.asarray(first, float) / np.asarray(pred, float))
    b, q = bucket(pred), np.linspace(0, 1, points)
    ok = np.isfinite(m)
    return np.array([np.quantile(m[ok & (b == k)] if (ok & (b == k)).any() else m[ok], q) for k in range(len(MISS_EDGES) + 1)])


def landing(pred: np.ndarray, miss: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """The chance TAB's first price lands in each band (runners x bands)."""
    lo, _ = cents(grid)
    edge = np.r_[lo, math.ceil(round(grid[-1] * 100, 6)) / 100] - 0.005
    pred, b, q = np.asarray(pred, float), bucket(pred), np.linspace(0, 1, miss.shape[1])
    out = np.zeros((len(pred), len(lo)))
    for k in range(len(miss)):
        i = np.flatnonzero((b == k) & np.isfinite(pred))
        if len(i):
            F = np.interp(np.log(edge[None, :] / pred[i, None]), miss[k], q, left=0.0, right=1.0)
            out[i] = np.diff(F, axis=1)
    return out


@lru_cache(maxsize=None)
def shapes(n: int) -> tuple:
    """Every pair of nested runs of n bands: (outer first, outer last, inner first, inner last)."""
    v = [(a, b, c, d) for a in range(n) for b in range(a, n) for c in range(a, b + 1) for d in range(c, b + 1)
         if (c, d) != (a, b)]
    return tuple(np.array(x) for x in zip(*v)) if v else (np.zeros(0, int),) * 4


def _best_run(cw, cs, a, b):
    """value and mean of the best single order over bands a to b (arrays), from the cumulative sums."""
    W, S = cw[:, b + 1] - cw[:, a], cs[:, b + 1] - cs[:, a]
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(W > 0, S * S / W, 0.0), np.where(W > 0, S / W, 0.0)


def fit(s: np.ndarray, w: np.ndarray, grid: np.ndarray, most: int = 2, chunk: int = 128) -> list:
    """Each runner's best one and (most = 2) two nested orders. s: its stake at each band, 0 where none (runners x bands);
    w: landing(). Returns, a runner, [orders with one, orders with two]: each a (value, [(first band, last band, stake)])
    with the largest order first; [] where it has no bet that could land."""
    mid = np.sqrt(np.asarray(grid[:-1]) * np.asarray(grid[1:]))
    s = np.asarray(s, float)
    om = np.asarray(w, float) * (mid - 1)[None, :]
    n, k = s.shape
    ia, ib = np.triu_indices(k)
    a, b, c, d = shapes(k)
    out: list = [[] for _ in range(n)]
    live = np.flatnonzero((om * s).sum(axis=1) > 0)
    for at in range(0, len(live), chunk):
        i = live[at:at + chunk]
        cw = np.c_[np.zeros(len(i)), np.cumsum(om[i], axis=1)]
        cs = np.c_[np.zeros(len(i)), np.cumsum(om[i] * s[i], axis=1)]
        v1, m1 = _best_run(cw, cs, ia, ib)
        j1 = v1.argmax(axis=1)
        if most > 1 and k > 1:
            WO, SO = cw[:, b + 1] - cw[:, a], cs[:, b + 1] - cs[:, a]
            WI, SI = cw[:, d + 1] - cw[:, c], cs[:, d + 1] - cs[:, c]
            with np.errstate(divide="ignore", invalid="ignore"):
                mi, mo = np.where(WI > 0, SI / WI, 0.0), np.where(WO - WI > 1e-15, (SO - SI) / (WO - WI), 0.0)
                v2 = np.where((mi > mo) & (mo > 0), mi * SI + mo * (SO - SI), 0.0)
            j2 = v2.argmax(axis=1)
        for r, row in enumerate(i):
            j = j1[r]
            one = (float(v1[r, j]), [(int(ia[j]), int(ib[j]), float(m1[r, j]))])
            out[row] = [one]
            if most > 1 and k > 1 and v2[r, j2[r]] > one[0] * (1 + 1e-9):
                z = j2[r]
                base, more = float(mo[r, z]), float(mi[r, z] - mo[r, z])
                pair = [(int(a[z]), int(b[z]), base), (int(c[z]), int(d[z]), more)]
                out[row].append((float(v2[r, z]), pair))
    return out


def deeper(fits: list, s: np.ndarray, w: np.ndarray, grid: np.ndarray, most: int = 3) -> list:
    """fit()'s answers with a third (and fourth, ...) nested order where one adds value: the best run that can go outside,
    between or inside the ones already there, every ring then staked at its own weighted mean."""
    mid = np.sqrt(np.asarray(grid[:-1]) * np.asarray(grid[1:]))
    s, om = np.asarray(s, float), np.asarray(w, float) * (mid - 1)[None, :]
    k = s.shape[1]
    A, B = np.triu_indices(k)
    out = []
    for r, f in enumerate(fits):
        f = list(f)
        cw, cs = np.r_[0, np.cumsum(om[r])], np.r_[0, np.cumsum(om[r] * s[r])]
        while f and len(f) >= 2 and len(f) < most:
            runs, best = [(a, b) for a, b, _ in f[-1][1]], (f[-1][0] * (1 + 1e-9), None)
            for at in range(len(runs) + 1):                       # the new run's place, widest first
                ok = np.ones(len(A), bool)
                if at:
                    ok &= (A >= runs[at - 1][0]) & (B <= runs[at - 1][1]) & ((A != runs[at - 1][0]) | (B != runs[at - 1][1]))
                if at < len(runs):
                    ok &= (A <= runs[at][0]) & (B >= runs[at][1]) & ((A != runs[at][0]) | (B != runs[at][1]))
                a, b = A[ok], B[ok]
                if not len(a):
                    continue
                lo = [np.full(len(a), x) for x, _ in runs[:at]] + [a] + [np.full(len(a), x) for x, _ in runs[at:]]
                hi = [np.full(len(a), x) for _, x in runs[:at]] + [b] + [np.full(len(a), x) for _, x in runs[at:]]
                W = np.array([cw[y + 1] - cw[x] for x, y in zip(lo, hi)])
                S = np.array([cs[y + 1] - cs[x] for x, y in zip(lo, hi)])
                W[:-1], S[:-1] = W[:-1] - W[1:], S[:-1] - S[1:]   # each ring without the run inside it
                with np.errstate(divide="ignore", invalid="ignore"):
                    m = np.where(W > 1e-15, S / W, 0.0)
                good = (m[0] > 0) & (np.diff(m, axis=0) > 0).all(axis=0)
                v = np.where(good, (m * S).sum(axis=0), 0.0)
                j = int(v.argmax())
                if v[j] > best[0]:
                    best = (float(v[j]), [(int(x[j]), int(y[j]), float(z)) for x, y, z in zip(lo, hi, np.diff(m[:, j], prepend=0.0))])
            if best[1] is None:
                break
            f.append(best)
        out.append(f)
    return out


def allot(fits: list, race: np.ndarray, cap: int, floor: float = 0.0) -> list:
    """Each race's orders, at most `cap`, the most valuable first: [(row, first band, last band, stake, value)] in the
    order to send them. Every step is the cheapest way up: a dog's first order, or its second, whichever adds the most.
    Orders worth `floor` or less of the race's best are left out."""
    by: dict = {}
    for r, f in enumerate(fits):
        if f:
            by.setdefault(race[r], []).append(r)
    out = []
    for rows in by.values():
        n = {r: 0 for r in rows}
        got: list = []
        while sum(n.values()) < cap:
            more = [(fits[r][n[r]][0] - (fits[r][n[r] - 1][0] if n[r] else 0.0), r) for r in rows if n[r] < len(fits[r])]
            if not more:
                break
            v, r = max(more, key=lambda x: (x[0], -x[1]))
            if v <= 0 or (got and v <= floor * got[0][1]):
                break
            n[r] += 1
            got.append((r, v))
        firsts = [r for i, (r, _) in enumerate(got) if r not in {x for x, _ in got[:i]}]
        val = dict(reversed([(r, v) for r, v in got]))
        send = [(r, *fits[r][n[r] - 1][1][0], val[r]) for r in firsts]
        for k in range(1, max(n.values(), default=0)):
            send += [(r, *fits[r][n[r] - 1][1][k], 0.0) for r in firsts if n[r] > k]
        out += send
    return out


def small(s: np.ndarray, pred: np.ndarray, race: np.ndarray, grid: np.ndarray, miss: np.ndarray = MISS, most: int = A_DOG,
          cap: int = A_RACE, step: float = STEP, top: float = np.inf) -> list:
    """The small sheet (Test 135's "up to four a dog, 8 a race, in $5 steps"): [(row, first band, last band, stake in
    units)] in the order to send them, every dog's first order before any second. s: each runner's stake in units at each
    band; pred: the TAB-open model's price for it (nan: no order). An order that rounds to nothing is left out.
    top: the most on one dog, which four rounded orders can add up to a little over; the last ones in give way."""
    s = np.where(np.isfinite(np.asarray(pred, float))[:, None], np.asarray(s, float), 0.0)
    w = landing(pred, miss, grid)
    got = allot(deeper(fit(s, w, grid, 2), s, w, grid, most), race, cap)
    out, on = [], {}
    for r, a, b, u, _ in got:
        u = round(min(round(u / step) * step, top - on.get(r, 0.0)), 6)
        if u >= step - 1e-9:
            out.append((r, a, b, u))
            on[r] = on.get(r, 0.0) + u
    return out
