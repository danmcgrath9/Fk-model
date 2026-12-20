"""One state's own model, tested the way it would run live (21 Dec 2026, founder: "make sure our model for QLD is firing and
we have done all the testing we can"). Shared by t_state_walk.py (each window priced by a model trained only on races
before it), t_state_break.py (where the profit comes from, what the rule's dials do) and t_state_tune.py (model settings,
judged on closeness to BSP). States are never mixed: a file holding several states is cut to the one asked for before
anything is built. Run from this folder with the dataset at ds/TAG.npz; inputs are cached in out/."""
import collections, os, sys, time
import numpy as np
import lab, bench as b, price_day as pdm, stage2, stake_rule

DED, TIERS = 0.16, (1.0, 1.25, 1.5)
CUTS4 = ["2026-01-01", "2026-03-18", "2026-06-03", "2026-10-09"]
BASE = dict(feature_fraction=0.2, extra_trees=True)

def cut_state(RAW, s):
    """The races of one state, as a dataset of their own (same cut as t_ownstate.py)."""
    nRun, nRace = len(RAW["race_idx"]), len(RAW["race_id"])
    keep_r = np.asarray(RAW["state"]).astype(str) == s; keep_u = keep_r[RAW["race_idx"]]
    new_idx = np.cumsum(keep_r) - 1; sub = {}
    for k, v in RAW.items():
        v = np.asarray(v)
        if k == "race_idx": sub[k] = new_idx[v[keep_u]].astype(np.int32)
        elif v.ndim and v.shape[0] == nRun: sub[k] = v[keep_u]
        elif v.ndim and v.shape[0] == nRace: sub[k] = v[keep_r]
        else: sub[k] = v
    return sub


def _inputs(D):
    ri = D["race_idx"]; nR = D["n_races"]
    F, nm = pdm.inputs()
    TR = stage2.trials(D["P"], D["past_fields"], ri); SEC = stage2.sections(D["S"], D["sec_fields"], D["P"], D["past_fields"], ri, nR)
    F = np.hstack([F, TR, SEC]).astype(np.float32); F[~np.isfinite(F)] = np.nan
    return F, list(nm) + [f"tr_{i}" for i in range(TR.shape[1])] + [f"sec_{i}" for i in range(SEC.shape[1])]


def build(path, tag, state=None, wide=False):
    """Dataset, inputs and their names for one state. tag names the cache; state cuts a several-state file first.
    wide: the inputs are built over every race in the file (all states), so the rolling records of a horse, jockey,
    trainer and sire follow them across borders, then cut to the state. The dataset returned is the state's own races
    only either way, so the model trains and is scored on that state alone."""
    os.makedirs("out", exist_ok=True)
    rows = None
    if wide:
        assert state, "wide inputs need the state to cut out"
        cf = f"out/F_{tag}_wide.npy"
        if not os.path.exists(cf):
            DA = b.load(path); pdm.install(DA); FA, nmA = _inputs(DA)
            np.save(cf, FA); open(f"out/F_{tag}_wide.txt", "w").write("\n".join(nmA)); del FA, DA
        z = np.load(path); rows = (z["state"].astype(str) == state)[z["race_idx"]]
    if state:
        base = tag; tag = f"{tag}_{state}"; tmp = f"out/_ds_{tag}.npz"
        if not os.path.exists(tmp): np.savez(tmp, **cut_state(dict(np.load(path)), state))
        path = tmp
    D = b.load(path); pdm.install(D)
    if wide:
        F = np.load(f"out/F_{base}_wide.npy", mmap_mode="r")[rows]; nm = open(f"out/F_{base}_wide.txt").read().split("\n"); tag += "_wide"
        assert len(F) == len(D["race_idx"])
    else:
        cf = f"out/F_{tag}.npy"
        if os.path.exists(cf):
            F = np.load(cf); nm = open(f"out/F_{tag}.txt").read().split("\n")
        else:
            F, nm = _inputs(D); np.save(cf, F); open(f"out/F_{tag}.txt", "w").write("\n".join(nm))
    lab.D = D; lab.ri0 = D["race_idx"]
    return D, np.asarray(F), nm, tag

def walk(D, F, nm, cuts, params=BASE, seeds=3, rounds=4000, evals=(4000,), label="", keep=None):
    """Each window (cut -> next cut) priced by a model trained on every race before the cut. Returns {rounds: p}."""
    if os.environ.get("QUICK"): seeds, rounds = 1, 150      # smoke test of the plumbing only
    ri = D["race_idx"]; rdate = np.asarray(D["date"]).astype(str); date = rdate[ri]
    out = {r: np.full(len(ri), np.nan) for r in evals}
    for k, cut in enumerate(cuts):
        hi = cuts[k + 1] if k + 1 < len(cuts) else "2099"
        train = np.arange(D["n_races"])[rdate < cut]; win = (date >= cut) & (date < hi)
        if not win.any(): continue
        acc = {r: [] for r in evals}
        for s in range(seeds):
            t1 = time.time()
            bst, _ = lab.train(F, nm, train, D["q"], params=params, seed=s, fixed_rounds=rounds)
            for r in evals: acc[r].append(np.log(b.softmax_races(bst.predict(F, num_iteration=min(r, rounds)))))
            if keep is not None: keep.append((cut, s, bst))
            print(f"{label} cut {cut} ({len(train)} races) seed {s} {time.time()-t1:.0f}s", flush=True)
        for r in evals: out[r][win] = b.softmax_races(np.mean(acc[r], 0))[win]
    return out

def bets(D, p, mult=0.95, lo=1.6, hi=15.0, cap=3.0):
    """The open-price rule, one row per bet: (runner index, stake, open, profit)."""
    ri = D["race_idx"]; nR = D["n_races"]; date = np.asarray(D["date"]).astype(str)[ri]
    won = np.asarray(D["finish"], float) == 1
    o = np.asarray(D["open"], float); bs = np.asarray(D["bsp"], float)
    okp = np.isfinite(o) & (o > 1); race_ok = np.bincount(ri, weights=~okp, minlength=nR) == 0
    field = np.bincount(ri, minlength=nR)[ri]
    meet = np.char.add(np.asarray(D["track"]).astype(str)[ri], np.char.add("|", date)); jk = np.asarray(D["jockey"]).astype(str)
    cnt = collections.Counter(zip(meet, jk)); only = np.array([cnt[(m, x)] == 1 for m, x in zip(meet, jk)])
    ok = np.isfinite(p); pp = np.where(ok, p, 0.5)
    base = ok & race_ok[ri] & np.isfinite(bs) & (pp > 0); qq = 1 / np.maximum(pp, 1e-9)
    mo = mult * (1.2 / np.maximum(pp, 1e-9) ** 0.82) ** (1 / 0.78); rows = []
    for i in np.where(base & (qq >= lo) & (qq <= hi) & (o >= mo) & (o < cap * qq))[0]:
        ch = lambda t: pp[i] ** 0.82 * t ** -0.22
        ts = [mo[i] * s for s in TIERS if mo[i] * s < cap * qq[i]]; tot = prev = 0.0
        for k, t in enumerate(ts):
            tp = ts[k + 1] if k + 1 < len(ts) else t
            s_ = stake_rule.stake(ch(tp), tp, only[i], field[i]); add = max(0.0, s_ - prev); prev = max(prev, s_)
            if o[i] >= t: tot += add
        if tot > 0: rows.append((i, tot, o[i], tot * (o[i] - 1) * (1 - DED) if won[i] else -tot))
    return np.array(rows, float).reshape(-1, 4)

def kl(D, p, hm):
    ri = D["race_idx"]; q = D["q"]
    hri = np.unique(ri[hm], return_inverse=True)[1]; nh = hri.max() + 1; qh = q[hm]; ph = p[hm]
    ok = np.bincount(hri, weights=(qh > 0), minlength=nh) == np.bincount(hri, minlength=nh); m = ok[hri]
    return np.sum(np.where(qh[m] > 0, qh[m] * np.log(np.maximum(qh[m], 1e-300) / np.maximum(ph[m], 1e-12)), 0)) / max(ok.sum(), 1)

def logloss(D, p, hm):
    mw = hm & (np.asarray(D["finish"], float) == 1); return -np.mean(np.log(np.maximum(p[mw], 1e-12)))

WINS = (("1 Jan - 17 Mar", "2026-01-01", "2026-03-18"), ("18 Mar - 2 Jun", "2026-03-18", "2026-06-03"),
        ("3 Jun - 8 Oct", "2026-06-03", "2026-10-09"), ("9 Oct on", "2026-10-09", "2027-01-01"), ("all 2026", "2026-01-01", "2027-01-01"))

def table(D, p, B=None, title=""):
    date = np.asarray(D["date"]).astype(str)[D["race_idx"]]; B = bets(D, p) if B is None else B
    bd = date[B[:, 0].astype(int)] if len(B) else np.array([])
    print(f"\n{title}\n| window | races | KL to BSP | log loss | bets | staked | profit | ROI |\n|---|---|---|---|---|---|---|---|")
    for nmw, lo, hi in WINS:
        hm = (date >= lo) & (date < hi) & np.isfinite(p)
        if not hm.any(): continue
        m = (bd >= lo) & (bd < hi); st = B[m, 1].sum(); pl = B[m, 3].sum()
        print(f"| {nmw} | {len(np.unique(D['race_idx'][hm]))} | {kl(D, p, hm):.4f} | {logloss(D, p, hm):.4f} | {m.sum()} | {st:.1f}u | {pl:+.1f}u | {pl/max(st,1e-9):+.1%} |", flush=True)


def month_cuts(first="2026-01-01", last="2026-12-01"):
    y, m = int(first[:4]), int(first[5:7]); out = []
    while f"{y}-{m:02d}-01" <= last:
        out.append(f"{y}-{m:02d}-01"); m += 1
        if m == 13: y, m = y + 1, 1
    return out

def month_table(D, p, B=None, title=""):
    """One row per calendar month, plus the running total, so a trend (or the lack of one) can be seen."""
    date = np.asarray(D["date"]).astype(str)[D["race_idx"]]; B = bets(D, p) if B is None else B
    bd = date[B[:, 0].astype(int)]; won = (np.asarray(D["finish"], float) == 1)[B[:, 0].astype(int)]; run = 0.0
    print(f"\n{title}\n| month | races | KL to BSP | bets | winners | staked | profit | ROI | running profit |\n|---|---|---|---|---|---|---|---|---|")
    for mo in sorted(set(d[:7] for d in date[np.isfinite(p)])):
        hm = np.char.startswith(date, mo) & np.isfinite(p); m = np.char.startswith(bd, mo); st = B[m, 1].sum(); pl = B[m, 3].sum(); run += pl
        print(f"| {mo} | {len(np.unique(D['race_idx'][hm]))} | {kl(D, p, hm):.4f} | {m.sum()} | {int(won[m].sum())} | {st:.1f}u | {pl:+.1f}u | {pl/max(st,1e-9):+.1%} | {run:+.1f}u |", flush=True)
