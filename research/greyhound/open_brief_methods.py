"""The open brief's methods (22 Dec 2026). Each takes the races before a refit month and the races to price, and returns
a positive number for each runner priced; open_brief.py turns them into chances, bets and a score.

The first round, chosen before any result was seen:

  gbm_same    the open model's own fit through this harness: it must land on p_open, or the harness is wrong
  gbm_bag     the open model's fit averaged over four, each on other inputs and races (its rounds chosen once)
  net_race    a neural network that reads the whole race at once: every runner is scored knowing the others (attention
              over the field), starting from TAB's first book, trained on BSP's chances; six fits averaged
  net_runs    net_race with each dog's last ten runs read in order by an attention layer, in place of our averages alone
  net_pre     net_runs, its run reader and runner layers first taught on every race since 2020 without TAB's price

What a live card can read (22 Dec 2026). Betfair publishes a month's BSP early the next month, so on a race morning a dog's
latest runs have only their starting price. The walks above read every earlier run at BSP. Two versions that do not:

  <name>_sp   a dog's earlier runs, and the market rating, at their starting price always
  <name>_pub  at BSP once Betfair would have published that run's month (the 8th of the next), the starting price before

The second round (22 Dec, after the first: net_pre alone forecast as well as the open model from scratch, and half of
each closed 41.9% of TAB's distance to BSP against 39.5%):

  net_big     net_pre two thirds wider, reading twelve runs, taught longer first
  net_huge    after net_big alone closed 41.6% against the open model's 39.5%: wider and longer again
  net_won     net_pre with a fifth of its label the winner itself, so it does not only copy the market's close
  net_free    net_pre without ours in its inputs, to differ more from the open model it is blended with

A method is a function (train, price, view, month) -> numbers. Nothing here prints a race, dog or price.
"""
from __future__ import annotations

import os
import sys
import time
from contextlib import contextmanager

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

VAL_MONTHS = 3
MAX_DOGS = 10
LAST = 10                                          # runs read per dog
ABOUT = {
    "gbm_same": "the open model's own fit, through this harness",
    "gbm_bag": "the open model's fit, four averaged",
    "net_race": "a neural network over the whole race, from TAB's first book",
    "net_runs": "net_race reading each dog's last ten runs in order",
    "net_pre": "net_runs first taught on every race without TAB's price",
    "net_big": "net_pre two thirds wider, twelve runs, taught longer first",
    "net_huge": "net_big wider and longer again: 256 wide, sixteen runs",
    "net_won": "net_pre with a fifth of its label the winner",
    "net_free": "net_pre without our own model's forecast in its inputs",
    "hx_ours": "the harness model's approach, no bookmaker's price (open_brief_harness.py)",
    "hx_open": "the harness model's approach with TAB's first price",
    "gbm_rate": "the open model's own fit with the harness side's two ratings added",
    "net_rate": "net_pre with the harness side's two ratings added",
}
SIZE = {"width": 96, "seq_width": 32}              # the network's layers, set by net()


MARKET_AS = "bsp"                                  # how an earlier run's market is read: bsp, sp or pub (see the top)
PUBLISHED_ON = 8                                   # the day of the next month a month's BSP counts as published


def plain(name: str) -> tuple:
    """(the method's own name, how it reads an earlier run's market)."""
    for end in ("_sp", "_pub"):
        if name.endswith(end):
            return name[:-len(end)], end[1:]
    return name, "bsp"


def about(name: str) -> str:
    base, how = plain(name)
    return ABOUT[base] + {"bsp": "", "sp": ", earlier runs at their starting price",
                          "pub": ", earlier runs at BSP only once Betfair had published it"}[how]


def published(run_day: np.ndarray, race_day: np.ndarray) -> np.ndarray:
    """Was a run's BSP out by the race's day? Days since 1970 (or dates), any shapes that broadcast."""
    a, b = (np.asarray(x).astype("datetime64[D]") for x in (run_day, race_day))
    gap = b.astype("datetime64[M]").astype(int) - a.astype("datetime64[M]").astype(int)
    dom = (b - b.astype("datetime64[M]").astype("datetime64[D]")).astype(int) + 1
    return (gap >= 2) | ((gap == 1) & (dom >= PUBLISHED_ON))


@contextmanager
def market_as(how: str):
    """MARKET_AS set for one fit or one card."""
    global MARKET_AS
    old, MARKET_AS = MARKET_AS, how
    try:
        yield
    finally:
        MARKET_AS = old


def needs_runs(name: str) -> bool:
    return plain(name)[0] in ("net_runs", "net_pre", "net_big", "net_huge", "net_won", "net_free", "hx_ours", "hx_open", "gbm_rate",
                    "net_rate")


def method(name: str):
    base, how = plain(name)
    if how != "bsp":
        fn = method(base)

        def as_known(*a):
            with market_as(how):
                return fn(*a)
        return as_known
    if name in ("hx_ours", "hx_open", "gbm_rate", "net_rate"):
        import open_brief_harness as HX
        return {"hx_ours": lambda *a: HX.hx(*a, tab=False), "hx_open": lambda *a: HX.hx(*a, tab=True),
                "gbm_rate": lambda *a: HX.rated(gbm, *a), "net_rate": lambda *a: HX.rated(net, *a, seq=True, pre=True)}[name]
    return {"gbm_same": lambda *a: gbm(*a, bags=1), "gbm_bag": lambda *a: gbm(*a, bags=4),
            "net_race": lambda *a: net(*a), "net_runs": lambda *a: net(*a, seq=True),
            "net_pre": lambda *a: net(*a, seq=True, pre=True),
            "net_big": lambda *a: net(*a, seq=True, **NET_BIG),
            "net_huge": lambda *a: net(*a, seq=True, pre=True, fits=6, width=256, seq_width=80, last=16, taught=18),
            "net_won": lambda *a: net(*a, seq=True, pre=True, won=0.2),
            "net_free": lambda *a: net(*a, seq=True, pre=True, without=OURS)}[name]


NET_BIG = dict(pre=True, fits=6, width=160, seq_width=48, last=12, taught=12)
OURS = ("x_lp_ours", "x_gap")                      # our own model's forecast among the inputs


def off(t: pd.DataFrame) -> np.ndarray:
    """TAB's first book over the runners that ran, in logs: where every method here starts."""
    return np.log(np.clip(t.tab.values.astype(float), 1e-12, None))


def split_val(t: pd.DataFrame, month) -> tuple:
    vs = (month - VAL_MONTHS).start_time.to_datetime64()
    return t.date.values < vs, t.date.values >= vs


# ---- the open model's own fit ---------------------------------------------------------------------------------------

def gbm_fit(train, view, month, bags=1, levels=None) -> dict:
    """Round 41's race softmax from TAB's book, as round 70 runs it (learning rate 0.04, up to 4,000 rounds chosen on the
    three months before by the winners' log loss). Its parts: the inputs, each category's values and the boosters."""
    import topaz_round41 as R41
    import topaz_round70 as R70
    parts = dict(cols=view.inputs + view.cats, cats=list(view.cats), bst=[],
                 levels=levels or {c: sorted(set(train[c])) for c in view.cats})
    old = R41.MAX_ROUNDS, R41.PARAMS
    R41.MAX_ROUNDS, R41.PARAMS = R70.WALK_ROUNDS, dict(R41.PARAMS, learning_rate=R70.LEARNING_RATE)
    try:
        use = train.full.values.astype(bool)
        a, v = split_val(train, month)
        a = a & use
        xt, q, o, race = gbm_inputs(parts, train), train.q.values.astype(float), off(train), train.race_id.values
        k, _, _ = R41.choose_rounds((xt[a], q[a], o[a], race[a]),
                                    (xt[v], train.won.values[v].astype(float), o[v], race[v]))
        for i in range(bags):
            if bags > 1:
                R41.PARAMS = dict(R41.PARAMS, seed=1 + i, feature_fraction=0.35, bagging_fraction=0.7)
            parts["bst"].append(R41.fit(xt[use], q[use], o[use], race[use], k))
        parts["rounds"] = int(k)
        return parts
    finally:
        R41.MAX_ROUNDS, R41.PARAMS = old


def gbm_inputs(parts: dict, t: pd.DataFrame) -> pd.DataFrame:
    x = t[parts["cols"]].rename(columns=lambda c: c[2:]).copy()
    for c in parts["cats"]:
        x[c[2:]] = pd.Categorical(x[c[2:]], categories=parts["levels"][c])
    return x


def gbm_score(parts: dict, t: pd.DataFrame) -> np.ndarray:
    x, s = gbm_inputs(parts, t), np.zeros(len(t))
    for bst in parts["bst"]:
        s += (bst.predict(x, raw_score=True) if bst is not None else 0.0) / len(parts["bst"])
    return np.exp(np.clip(s + off(t), -30, 30))


def gbm(train, price, view, month, bags=1):
    """The open model's own fit, walked: gbm_fit on the races before the month, gbm_score on the month's."""
    levels = {c: sorted(set(train[c]) | set(price[c])) for c in view.cats}
    return gbm_score(gbm_fit(train, view, month, bags, levels), price)


# ---- a dog's last runs, in order ------------------------------------------------------------------------------------

def run_tokens(runs: pd.DataFrame) -> tuple:
    """Every run as a row of numbers a network can read, sorted by dog and day: (tokens, dog codes, days, names, dogs,
    tracks). Times are set against the track and distance's own median of the runs on EARLIER days. MARKET_AS says what
    the "mkt" token holds; sequences() reads "pub" run by run against the race's day."""
    r = runs.sort_values(["date", "race_id"], kind="mergesort").reset_index(drop=True)
    g = [r.track, r.distance if "distance" in r else pd.Series(0, index=r.index)]

    def par(c):
        day = r.groupby([*g, r.date])[c].median()
        m = day.groupby(level=[0, 1]).transform(lambda s: s.rolling(60, min_periods=5).median().shift())
        return pd.MultiIndex.from_arrays([*g, r.date]).map(m).values.astype(float)
    f = pd.to_numeric(r.get("field", np.nan), errors="coerce").astype(float)
    n = r.groupby("race_id").dog.transform("size").astype(float)
    f = f.fillna(n)
    tok = {
        "place": (r.h_finish - 1) / (f - 1).clip(lower=1), "won": r.h_won, "no_result": r.h_finish.isna().astype(float),
        "margin": np.log1p(r.h_margin.clip(0, 30)), "time": (r.h_time - par("h_time")).clip(-3, 3),
        "split": (r.h_split - par("h_split")).clip(-1, 1), "sp": np.log(r.h_p_sp.clip(1e-3)),
        "mkt": np.log(r["h_p_sp" if MARKET_AS == "sp" else "h_p_mkt"].clip(1e-3)) if "h_p_mkt" in r else np.nan,
        "early": r.get("h__early", np.nan), "late": r.get("h__late", np.nan),
        "box": (r.get("box", np.nan) - 4.5) / 3, "distance": (r.get("distance", np.nan) - 450) / 150, "field": (f - 7) / 2,
    }
    names = list(tok)
    T = np.column_stack([np.broadcast_to(np.asarray(tok[c], "float32"), len(r)) for c in names]).astype("float32")
    codes, _ = pd.factorize(r.dog.values)
    day = r.date.values.astype("datetime64[D]").astype("int64")
    o = np.lexsort((np.arange(len(r)), day, codes))
    return T[o], codes[o], day[o], names, r.dog.values[o], r.track.values[o]


def sequences(t: pd.DataFrame, bank: tuple, last: int = LAST) -> np.ndarray:
    """(rows, LAST, tokens + 3) for each runner's last runs on EARLIER days, newest first; blank slots are all nan.
    The three added: years since the run, the same track or not, and a mark that the slot holds a run."""
    T, codes, day, names, dogs, tracks = bank
    mkt, sp = names.index("mkt"), names.index("sp")
    first = {d: i for i, d in reversed(list(enumerate(dogs)))}
    at = np.array([first.get(d, -1) for d in t.dog.values.astype(str)])
    td = t.date.values.astype("datetime64[D]").astype("int64")
    # rows of the dog's block with day < td: one key for (block, day), which sorts as the bank does
    code_of = np.where(at >= 0, codes[np.clip(at, 0, None)], -1)
    key = codes.astype("int64") * 100000 + day
    end = np.searchsorted(key, code_of.astype("int64") * 100000 + td, side="left")
    out = np.full((len(t), last, T.shape[1] + 3), np.nan, "float32")
    for j in range(last):
        i = end - 1 - j
        ok = (at >= 0) & (i >= at)
        ii = i[ok]
        if not (day[ii] < td[ok]).all():
            raise RuntimeError("a run on or after the day it is read for")
        out[ok, j, :-3] = T[ii]
        if MARKET_AS == "pub":
            out[ok, j, mkt] = np.where(published(day[ii], td[ok]), T[ii, mkt], T[ii, sp])
        out[ok, j, -3] = (td[ok] - day[ii]) / 365.25
        out[ok, j, -2] = (tracks[ii] == t.track_now.values[ok]).astype("float32")
        out[ok, j, -1] = 1.0
    return out


# ---- the network ----------------------------------------------------------------------------------------------------

class Scale:
    """Each input squeezed to its middle 99% and scaled on the training rows, blank as 0 beside a blank mark, and set
    against its race's mean."""

    def __init__(self, X: np.ndarray):
        self.lo, self.hi = np.nanpercentile(X, [0.5, 99.5], axis=0)
        Z = np.clip(X, self.lo, self.hi)
        self.mu, self.sd = np.nanmean(Z, axis=0), np.nanstd(Z, axis=0)
        self.ok = np.isfinite(self.mu) & (self.sd > 1e-6)
        self.blank = np.isnan(X).mean(axis=0) > 0.01

    def __call__(self, X: np.ndarray, race: np.ndarray) -> np.ndarray:
        ok = self.ok
        Z = (np.clip(X[:, ok], self.lo[ok], self.hi[ok]) - self.mu[ok]) / self.sd[ok]
        miss = np.isnan(Z)
        rel = Z - pd.DataFrame(Z).groupby(race).transform("mean").values
        return np.column_stack([np.where(miss, 0, Z), np.where(np.isnan(rel), 0, rel),
                                np.isnan(X[:, self.blank])]).astype("float32")


def pack(race: np.ndarray) -> tuple:
    """(row index by race and slot, mask) for up to MAX_DOGS runners a race."""
    first = np.flatnonzero(np.r_[True, race[1:] != race[:-1]])
    n = np.diff(np.r_[first, len(race)])
    slot = np.arange(len(race)) - np.repeat(first, n)
    if n.max() > MAX_DOGS:
        raise ValueError(f"a race of {n.max()} runners")
    idx = np.zeros((len(first), MAX_DOGS), "int32")
    mask = np.zeros((len(first), MAX_DOGS), bool)
    r = np.repeat(np.arange(len(first)), n)
    idx[r, slot], mask[r, slot] = np.arange(len(race)), True
    return idx, mask


def init_params(key, n_in, cats, n_tok):
    import jax
    width, seq_width = SIZE["width"], SIZE["seq_width"]
    k = iter(jax.random.split(key, 40))

    def dense(a, b, scale=1.0):
        return {"w": jax.random.normal(next(k), (a, b)) * scale * np.sqrt(2.0 / (a + b)), "b": np.zeros(b, "float32")}
    p = {"emb": [jax.random.normal(next(k), (n + 1, 4)) * 0.05 for n in cats]}
    extra = 4 * len(cats)
    if n_tok:
        p["tok1"], p["tok2"] = dense(n_tok, seq_width), dense(seq_width, seq_width)
        p["att"] = dense(seq_width, 4)
        extra += 4 * seq_width
    p["in"], p["mid"] = dense(n_in + extra, width), dense(width, width)
    p["q"], p["k"], p["v"] = dense(width, 48), dense(width, 48), dense(width, width)
    p["ff"] = dense(2 * width, width)
    p["out"] = dense(width, 1, 0.01)
    p["scale"] = np.zeros(1, "float32")                       # how far TAB's book itself is stretched
    return p


def forward(p, x, cat, seq, mask, offset, key=None, drop=0.0, with_offset=True):
    """Scores (races, dogs) for a batch: x (races, dogs, inputs), cat (races, dogs, cats), seq or None."""
    import jax
    import jax.numpy as jnp

    def d(layer, h):
        return h @ layer["w"] + layer["b"]

    def dropout(h, i):
        if key is None or not drop:
            return h
        keep = jax.random.bernoulli(jax.random.fold_in(key, i), 1 - drop, h.shape)
        return jnp.where(keep, h / (1 - drop), 0.0)
    parts = [x] + [e[cat[..., i]] for i, e in enumerate(p["emb"])]
    if seq is not None:
        there = seq[..., -1] > 0
        h = jax.nn.gelu(d(p["tok1"], seq))
        h = jax.nn.gelu(d(p["tok2"], h)) + h
        a = jnp.where(there[..., None], d(p["att"], h), -1e9)
        w = jax.nn.softmax(a, axis=-2) * there.any(-1)[..., None, None]
        parts.append(jnp.einsum("...lh,...lw->...hw", w, h).reshape(*h.shape[:-2], -1))
    h = dropout(jnp.concatenate(parts, -1), 1)
    h = dropout(jax.nn.gelu(d(p["in"], h)), 2)
    h = h + dropout(jax.nn.gelu(d(p["mid"], h)), 3)
    q, k, v = d(p["q"], h), d(p["k"], h), d(p["v"], h)
    a = jnp.einsum("rih,rjh->rij", q, k) / np.sqrt(q.shape[-1])
    a = jax.nn.softmax(jnp.where(mask[:, None, :], a, -1e9), -1)
    h = h + dropout(jax.nn.gelu(d(p["ff"], jnp.concatenate([h, a @ v], -1))), 4)
    s = d(p["out"], h)[..., 0]
    if with_offset:
        s = s + offset * (1 + p["scale"][0])
    return jnp.where(mask, s, -1e9)


def fit_net(data, epochs, seed, start=None, val=None, lr=1.5e-3, drop=0.35, decay=0.02, batch=256, with_offset=True,
            patience=4):
    """Trained on data (x, cat, seq, idx, mask, offset, label); with val, stops when the validation's loss has not
    improved for `patience` passes and returns the best pass. (params, passes, best validation loss)."""
    import jax
    import jax.numpy as jnp
    import optax
    x, cat, seq, idx, mask, offs, y = data
    n = len(idx)
    steps = max(1, n // batch)
    p = start if start is not None else init_params(jax.random.PRNGKey(seed), x.shape[1], [int(c) for c in CATN], 0 if seq is None else seq.shape[-1])
    opt = optax.chain(optax.clip_by_global_norm(1.0),
                      optax.adamw(optax.warmup_cosine_decay_schedule(0.0, lr, steps, steps * max(epochs, 2), lr / 50),
                                  weight_decay=decay))
    st = opt.init(p)

    def get(r):
        i = idx[r]
        return (x[i], cat[i], None if seq is None else seq[i], mask[r], offs[i] * mask[r], y[i] * mask[r])

    def loss(p, b, key, dr):
        bx, bc, bs, bm, bo, by = b
        lp = jax.nn.log_softmax(forward(p, bx, bc, bs, bm, bo, key, dr, with_offset), -1)
        return -(by * jnp.where(bm, lp, 0.0)).sum() / len(bm)

    @jax.jit
    def step(p, st, b, key):
        g = jax.grad(loss)(p, b, key, drop)
        up, st = opt.update(g, st, p)
        return optax.apply_updates(p, up), st
    test = jax.jit(lambda p, b: loss(p, b, None, 0.0) * len(b[3]))
    rng = np.random.default_rng(seed)
    best, best_p, best_e, bad, key = np.inf, p, epochs, 0, jax.random.PRNGKey(1000 + seed)
    for e in range(epochs):
        order = rng.permutation(n)
        for s in range(steps):
            key, sub = jax.random.split(key)
            p, st = step(p, st, get(order[s * batch:(s + 1) * batch]), sub)
        if val is not None:
            v = val_loss(test, p, val)
            if v < best - 1e-6:
                best, best_p, best_e, bad = v, p, e + 1, 0
            else:
                bad += 1
                if bad >= patience:
                    break
    return (best_p, best_e, best) if val is not None else (p, epochs, np.nan)


CATN: list = []                                    # sizes of the category lists, set by net() for init_params


def val_loss(test, p, val, batch=512) -> float:
    x, cat, seq, idx, mask, offs, y = val
    tot = 0.0
    n = len(idx) - len(idx) % batch if len(idx) >= batch else len(idx)      # one batch shape, one compile
    for s in range(0, n, min(batch, n)):
        r = np.arange(s, min(s + batch, n))
        i = idx[r]
        tot += float(test(p, (x[i], cat[i], None if seq is None else seq[i], mask[r], offs[i] * mask[r], y[i] * mask[r])))
    return tot / n


def predict_net(p, data, with_offset=True, batch=512) -> np.ndarray:
    import jax
    x, cat, seq, idx, mask, offs, _ = data
    f = jax.jit(lambda p, bx, bc, bs, bm, bo: forward(p, bx, bc, bs, bm, bo, with_offset=with_offset))
    out = np.zeros(len(x))
    for s in range(0, len(idx), batch):
        r = np.arange(s, min(s + batch, len(idx)))
        i = idx[r]
        sc = np.asarray(f(p, x[i], cat[i], None if seq is None else seq[i], mask[r], offs[i] * mask[r]))
        out[i[mask[r]]] = sc[mask[r]]
    return out


def predict_np(p, data, with_offset=True) -> np.ndarray:
    """predict_net without jax, for a live morning: the same sums in numpy (tests hold the two together)."""
    x, cat, seq, idx, mask, offs, _ = data

    def d(layer, h):
        return h @ np.asarray(layer["w"]) + np.asarray(layer["b"])

    def gelu(h):                                    # jax.nn.gelu's own (tanh) form
        return 0.5 * h * (1 + np.tanh(np.sqrt(2 / np.pi) * (h + 0.044715 * h ** 3)))

    def softmax(a, axis):
        e = np.exp(a - a.max(axis=axis, keepdims=True))
        return e / e.sum(axis=axis, keepdims=True)
    parts = [x] + [np.asarray(e)[cat[:, i]] for i, e in enumerate(p["emb"])]
    if seq is not None:
        there = seq[..., -1] > 0
        h = gelu(d(p["tok1"], seq))
        h = gelu(d(p["tok2"], h)) + h
        w = softmax(np.where(there[..., None], d(p["att"], h), -1e9), -2) * there.any(-1)[..., None, None]
        parts.append(np.einsum("nlh,nlw->nhw", w, h).reshape(len(x), -1))
    h = gelu(d(p["in"], np.concatenate(parts, -1)))
    h = (h + gelu(d(p["mid"], h)))[idx]              # races, dogs, width
    q, k, v = d(p["q"], h), d(p["k"], h), d(p["v"], h)
    a = softmax(np.where(mask[:, None, :], np.einsum("rih,rjh->rij", q, k) / np.sqrt(q.shape[-1]), -1e9), -1)
    h = h + gelu(d(p["ff"], np.concatenate([h, a @ v], -1)))
    s = d(p["out"], h)[..., 0]
    if with_offset:
        s = s + offs[idx] * mask * (1 + np.asarray(p["scale"])[0])
    out = np.zeros(len(x))
    out[idx[mask]] = s[mask]
    return out


def net_data(parts: dict, t: pd.DataFrame, S) -> tuple:
    """The rows as the network reads them: (inputs, categories, last runs, races, mask, TAB's book in logs)."""
    race = t.race_id.values
    x = parts["scale"](t[parts["inputs"]].values.astype("float32"), race)
    cat = np.zeros((len(t), len(parts["cats"])), "int32")
    for j, (c, m) in enumerate(zip(parts["cats"], parts["names"])):
        cat[:, j] = t[c].map(m).fillna(0).astype(int)              # 0: never seen before the month
    if S is not None:
        S = np.where(np.isnan(S), 0, S).astype("float32")
    return (x, cat, S, *pack(race), np.maximum(off(t), -12).astype("float32"))


def net_fit(train, view, month, bank=None, S=None, pre=False, fits=6, epochs=40, width=96, seq_width=32, last=LAST, taught=8,
            won=0.0, without=()) -> dict:
    """The neural network's parts: passes chosen on the three months before, then refitted on every race before the month.
    bank: run_tokens of the runs; S: the training rows' last runs. won: the share of the label that is the winner rather
    than BSP's chances. without: inputs left out."""
    t0 = time.monotonic()
    SIZE.update(width=width, seq_width=seq_width)
    inputs = [c for c in view.inputs if c not in without]
    names = [{v: i + 1 for i, v in enumerate(sorted(train[c].unique()))} for c in view.cats]
    CATN[:] = [len(m) + 1 for m in names]
    parts = dict(inputs=inputs, cats=list(view.cats), names=names, last=last, params=[],
                 scale=Scale(train[inputs].values.astype("float32")))
    x, cat, S, idx, mask, offs = net_data(parts, train, S)
    q = np.nan_to_num(train.q.values.astype("float32"))
    y = (1 - won) * q + won * np.nan_to_num(train.won.values.astype("float32")) if won else q
    full = train.full.fillna(False).astype(bool).values

    def data(rr, label=y):                          # rounds are chosen on BSP's chances either way
        return x, cat, S, idx[rr], mask[rr], offs, label
    rfirst = idx[:, 0]
    tr = np.flatnonzero(full[rfirst])
    late = train.date.values[rfirst[tr]] >= (month - VAL_MONTHS).start_time.to_datetime64()
    start = pretrained(view, month, parts["scale"], names, bank, inputs, taught, last) if pre else None
    e, tail = None, []
    for i in range(fits):
        if i < 2:                                  # the passes chosen twice and averaged: one choice is noisy
            _, best, _ = fit_net(data(tr[~late]), epochs, i, start=start, val=data(tr[late], q))
            tail.append(best)
            e = max(1, int(round(np.mean(tail) * 1.1)))        # a little longer on a little more data
        p, _, _ = fit_net(data(tr), e, 100 + i, start=start)
        parts["params"].append(p)
    print(f"  {month}: {x.shape[1]} inputs" + (f", {S.shape[1]} runs of {S.shape[2]}" if S is not None else "")
          + f", {e} passes, {(time.monotonic() - t0) / 60:.1f} minutes", flush=True)
    return parts


def net_score(parts: dict, t: pd.DataFrame, S=None, predict=None) -> np.ndarray:
    d = (*net_data(parts, t, S), None)
    s = np.zeros(len(t))
    for p in parts["params"]:
        s += (predict or predict_net)(p, d) / len(parts["params"])
    return np.exp(s - pd.Series(s).groupby(t.race_id.values).transform("max").values).clip(1e-9)


def net(train, price, view, month, seq=False, last=LAST, **kw):
    """The neural network, walked: net_fit on the races before the month, net_score on the month's."""
    bank = run_tokens(view.all_runs) if seq else None
    S, Sp = (sequences(t.assign(track_now=t["x_track"].values), bank, last) if seq else None for t in (train, price))
    return net_score(net_fit(train, view, month, bank, S, last=last, **kw), price, Sp)


def pretrained(view, month, sc: Scale, names: list, bank: tuple | None, inputs: list, passes=8, last=LAST,
               since="2020-01-01"):
    """The network taught on every race since 2020 before the month, from form alone (no TAB price, no offset), toward
    where the market closed (BSP, else the starting price). Inputs the runs do not carry are blank. Its weights are
    where net()'s fits then start."""
    r = view.runs[(view.runs.date >= since).values].sort_values(["date", "race_id"], kind="mergesort")
    g = r.race_id.values
    ok = r.h_p_mkt.notna().groupby(g).transform("all").values & (r.groupby("race_id").dog.transform("size") <= MAX_DOGS).values
    r = r[ok].reset_index(drop=True)
    race = r.race_id.values
    X = np.column_stack([r[c[2:]].values.astype("float32") if c[2:] in r else np.full(len(r), np.nan, "float32")
                         for c in inputs])
    x = sc(X, race)
    del X
    cat = np.column_stack([r[c[2:]].map(m).fillna(0).astype("int32") for c, m in zip(view.cats, names)])
    S = None
    if bank is not None:
        S = sequences(r.assign(track_now=r.track.values), bank, last)
        S = np.where(np.isnan(S), 0, S).astype("float32")
    idx, mask = pack(race)
    y = (r.h_p_mkt / r.groupby("race_id").h_p_mkt.transform("sum")).values.astype("float32")
    p, _, _ = fit_net((x, cat, S, idx, mask, np.zeros(len(r), "float32"), y), passes, 7, drop=0.2, with_offset=False)
    # taught without TAB's price, its last layer says far more than a correction to TAB should: start that one small
    p["out"] = {"w": p["out"]["w"] * 0.1, "b": p["out"]["b"] * 0.0}
    print(f"  {month}: first taught on {len(idx):,} races", flush=True)
    return p
