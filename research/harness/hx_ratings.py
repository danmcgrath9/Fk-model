"""One rating per horse, from who it raced and beat (22 Dec 2026, founder: do for harness what Dave Pfundt does with Form King).

Pfundt's method: one number per run, turned into prices, then the curve calibrated; no market blended in. His number is a
time rating at weight-for-age, checked by hand. Harness times turn on pace more than on the horse, and three states have no times
at all, so here the number comes from form lines: a horse's rating moves by how it finished against each rival compared with how
its rating said it should. Beating good horses is worth more than beating poor ones, which no input so far could see.

ratings(df, margins) walks the races in start order. A runner's score = horse + driver + trainer + draw (track, gait, number) +
handicap metres x a learned weight. Before each race the scores are read off (nothing from the race itself); after it each part
moves by K x (actual - expected), averaged over rivals. Where metres beaten are known (Victoria, Tasmania) "actual" is graded by
the gap; elsewhere by finishing order, all outside the first four level. Races starting together are read before any is updated.
"""
import numpy as np, pandas as pd

BASE = dict(kh=.55, kh2=.16, tau=4.0, kd=.035, kt=.03, kb=.02, kz=.002, gap=6.0)
OUT = ["rt_score", "rt_horse", "rt_driver", "rt_trainer", "rt_draw", "rt_runs"]


TUNED = dict(kh=.1375, kh2=.08, tau=3.6, kd=.035, kt=.054, kb=.005, kz=.0018, gap=2.7)      # chosen on Jan to Jun 2025 (Test 21)


def add_inputs(d, o, pre="rt"):
    """The ratings (from ratings()) as inputs for the form model, on rows in the same order. Returns the new column names."""
    new = [pre + c[2:] for c in OUT]
    for i, c in enumerate(new):
        d[c] = o[:, i]
    g = d.groupby("race")
    for c in (f"{pre}_score", f"{pre}_horse", f"{pre}_driver"):
        d[f"{c}_vs"] = d[c] - g[c].transform("mean"); d[f"{c}_rank"] = g[c].rank(ascending=False, method="min"); new += [f"{c}_vs", f"{c}_rank"]
    d[f"{pre}_field"] = g[f"{pre}_horse"].transform("mean"); d[f"{pre}_top_gap"] = d[f"{pre}_score"] - g[f"{pre}_score"].transform("max")
    return new + [f"{pre}_field", f"{pre}_top_gap"]


def codes(s):
    c, _ = pd.factorize(s); return c            # -1 = missing


def prepare(df, margins=None):
    """df: bw_live.frame rows (hkey, driver, trainer, draw_key, handicap, bw_pos, res, start, race, number)."""
    d = df[["race", "start", "hkey", "driver", "trainer", "draw_key", "handicap", "bw_pos", "res", "number", "won"]].copy()
    d["margin"] = np.nan
    if margins is not None:
        m = margins.drop_duplicates(["race", "number"]).set_index(["race", "number"]).margin
        d["margin"] = m.reindex(pd.MultiIndex.from_arrays([d.race, d.number])).to_numpy()
    d["row"] = np.arange(len(d))
    d = d.sort_values(["start", "race"], kind="stable")
    race = codes(d.race); cut = np.flatnonzero(np.r_[True, race[1:] != race[:-1]]); end = np.r_[cut[1:], len(d)]
    hc = pd.to_numeric(d.handicap, errors="coerce").fillna(0).clip(0, 60).to_numpy(float)
    mg = d.margin.to_numpy(float)
    return dict(row=d.row.to_numpy(), cut=cut, end=end, start=d.start.to_numpy()[cut], h=codes(d.hkey), d=codes(d.driver), t=codes(d.trainer),
                b=codes(d.draw_key), hc=hc, keys={k: pd.factorize(d[c])[1] for k, c in (("h", "hkey"), ("d", "driver"), ("t", "trainer"), ("b", "draw_key"))}, pos=d.bw_pos.to_numpy(float), res=d.res.to_numpy(bool)[cut], mg=mg, n=len(d))


TUNED_MARKET = dict(kh=.5, kh2=.8, tau=2.0, kd=.09, kt=.09, kb=.018, kz=.002, gap=1.0)      # where Test 22's search ended, on Jan to Jun 2025
MARKET = dict(kh=1.0, kh2=.8, tau=2.0, kd=.05, kt=.05, kb=.01, kz=.002, gap=1.0)


def last_chance(df):
    """Each runner's chance at TAB's LAST price, whole field only. Only ever used after the race, to update a rating."""
    inv = (1 / df.tab_last).where(df.tab_last > 1); g = inv.groupby(df.race)
    return (inv / g.transform("sum")).where(inv.notna().groupby(df.race).transform("all"))


def ratings(P, market=None, keep=None, **kw):
    """market: chances (last_chance) in df order. Then a race teaches by how TAB finally rated the runners against each other
    instead of by how they finished: the same rival-by-rival rating, of far less noisy evidence. Races without it teach nothing.
    keep: a dict to fill with where every rating stands after the last race, for ahead()."""
    pm = None if market is None else np.asarray(market, float)[P["row"]]
    p = {**BASE, **kw}; n = P["n"]; size = lambda k: P[k].max() + 2          # the last slot is "missing" (code -1), kept at 0
    H, N, D, T, B = np.zeros(size("h")), np.zeros(size("h")), np.zeros(size("d")), np.zeros(size("t")), np.zeros(size("b"))
    z = 0.0; out = np.zeros((n, 6)); wait = []; last = None

    def settle():
        nonlocal z
        for i, j in wait:
            s = out[i:j, 0]; k = j - i
            po = P["pos"][i:j]; po = np.where(np.isfinite(po), po, 99.0); m = P["mg"][i:j]
            if pm is not None:
                q = pm[i:j]
                if not np.isfinite(q).all():
                    continue
                act = q[:, None] / (q[:, None] + q[None, :])
            elif np.isfinite(m).all():
                m = np.clip(m, 0, 60); act = 1 / (1 + np.exp(np.clip((m[:, None] - m[None, :]) / p["gap"], -30, 30)))
                act = .5 * act + .5 * np.where(po[:, None] < po[None, :], 1.0, np.where(po[:, None] > po[None, :], 0.0, .5))
            else:
                act = np.where(po[:, None] < po[None, :], 1.0, np.where(po[:, None] > po[None, :], 0.0, .5))
            exp = 1 / (1 + np.exp(np.clip(s[None, :] - s[:, None], -30, 30)))
            g = (act - exp).sum(1) / max(k - 1, 1)
            h = P["h"][i:j]
            H[h] += (p["kh"] / (1 + N[h] / p["tau"]) + p["kh2"]) * g; N[h] += 1
            np.add.at(D, P["d"][i:j], p["kd"] * g); np.add.at(T, P["t"][i:j], p["kt"] * g); np.add.at(B, P["b"][i:j], p["kb"] * g)
            z += p["kz"] * float((g * P["hc"][i:j]).sum()) / 10
            H[-1] = N[-1] = D[-1] = T[-1] = B[-1] = 0.0
        wait.clear()
    for r, (i, j) in enumerate(zip(P["cut"], P["end"])):
        if P["start"][r] != last:
            settle(); last = P["start"][r]
        h, d, t, b = P["h"][i:j], P["d"][i:j], P["t"][i:j], P["b"][i:j]
        out[i:j, 1], out[i:j, 2], out[i:j, 3], out[i:j, 4], out[i:j, 5] = H[h], D[d], T[t], B[b] + z * P["hc"][i:j] / 10, N[h]
        out[i:j, 0] = out[i:j, 1:5].sum(1)
        if P["res"][r]:
            wait.append((i, j))
    f = np.empty_like(out); f[P["row"]] = out
    if keep is not None:
        settle(); keep.update({k: pd.Series(x[:len(P["keys"][q])], P["keys"][q]) for k, x, q in (("H", H, "h"), ("N", N, "h"), ("D", D, "d"), ("T", T, "t"), ("B", B, "b"))}, z=z)
    return f


def ahead(S, df):
    """The ratings of runners in races still to come, from a finished pass (ratings(keep=S)): same columns as ratings()."""
    get = lambda k, c: S[k].reindex(df[c]).fillna(0.0).to_numpy(); hc = pd.to_numeric(df.handicap, errors="coerce").fillna(0).clip(0, 60).to_numpy(float)
    x = np.column_stack([np.zeros(len(df)), get("H", "hkey"), get("D", "driver"), get("T", "trainer"), get("B", "draw_key") + S["z"] * hc / 10, get("N", "hkey")])
    x[:, 0] = x[:, 1:5].sum(1); return x


def price(score, race, lam, skew=0.0):
    """Ratings to chances: exp(lam x score) over the race, then Pfundt's favourite / longshot skew: chance^(1 + skew), renormalised."""
    s = pd.Series(np.asarray(score, float) * lam).reset_index(drop=True); r = pd.Series(np.asarray(race)).reset_index(drop=True)
    e = np.exp(s - s.groupby(r).transform("max")); q = e / e.groupby(r).transform("sum")
    q = q ** (1 + skew); return (q / q.groupby(r).transform("sum")).to_numpy()
