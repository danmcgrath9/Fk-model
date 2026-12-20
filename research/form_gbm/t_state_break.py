"""Where a state's walk-forward profit comes from (price bands, tracks, field size, day, distance, against BSP), how
much of it is luck (race days resampled), and what the rule's dials do in each half of the year. Totals only, never a
runner's price. Run t_state_walk.py first.

    python3.13 t_state_break.py TAG [ROUNDS] [NAME] [STATE] [wide]"""
import sys, datetime, numpy as np, statelab as qlab
tag = sys.argv[1]; rounds = sys.argv[2] if len(sys.argv) > 2 else "4000"; name = sys.argv[3] if len(sys.argv) > 3 else "base"
state = sys.argv[4].upper() if len(sys.argv) > 4 else None
D, F, nm, tag = qlab.build(f"ds/{tag}.npz", tag, state, wide="wide" in sys.argv)
p = np.load(f"out/wf_{tag}_{name}_{rounds}.npy")
ri = D["race_idx"]; rdate = np.asarray(D["date"]).astype(str); date = rdate[ri]
track = np.asarray(D["track"]).astype(str)[ri]; field = np.bincount(ri, minlength=D["n_races"])[ri]
dist = np.asarray(D["distance"], float)[ri]; going = np.asarray(D["going"], float)[ri]
bsp = np.asarray(D["bsp"], float); won = np.asarray(D["finish"], float) == 1
wd = np.array([datetime.date.fromisoformat(d).weekday() for d in rdate])[ri]
_tc = {}
for t in np.asarray(D["track"]).astype(str): _tc[t] = _tc.get(t, 0) + 1
_rank = sorted(_tc, key=lambda t: -_tc[t])
def grp(t):
    """Tracks by how often they race: the busiest five, the next ten, the rest."""
    k = _rank.index(t); return "busiest 5 tracks" if k < 5 else "next 10 tracks" if k < 15 else "the rest"
H = (("H1 1 Jan-2 Jun", "2026-01-01", "2026-06-03"), ("H2 3 Jun on", "2026-06-03", "2027"))

def line(lbl, B, m):
    out = f"| {lbl} |"
    for _, lo, hi in H:
        d = date[B[:, 0].astype(int)]; mm = m & (d >= lo) & (d < hi); st = B[mm, 1].sum(); pl = B[mm, 3].sum()
        out += f" {mm.sum()} | {st:.0f}u | {pl:+.0f}u | {pl/max(st,1e-9):+.1%} |"
    st = B[m, 1].sum(); pl = B[m, 3].sum(); out += f" {m.sum()} | {pl:+.0f}u | {pl/max(st,1e-9):+.1%} |"; print(out)
HEAD = "| H1 bets | H1 staked | H1 profit | H1 ROI | H2 bets | H2 staked | H2 profit | H2 ROI | all bets | all profit | all ROI |\n|---|" + "---|" * 11

B = qlab.bets(D, p); ix = B[:, 0].astype(int); o = B[:, 2]; qq = 1 / p[ix]
def cut(title, keyf, bins):
    print(f"\n### {title}\n| band {HEAD}")
    for lbl, f in bins: line(lbl, B, f(keyf))
def rng(lo, hi): return lambda v: (v >= lo) & (v < hi)
cut("Our rated price", qq, [("1.6-3", rng(0, 3)), ("3-5", rng(3, 5)), ("5-8", rng(5, 8)), ("8-15", rng(8, 99))])
cut("Open price taken", o, [("under 3", rng(0, 3)), ("3-5", rng(3, 5)), ("5-10", rng(5, 10)), ("10-20", rng(10, 20)), ("20+", rng(20, 1e9))])
cut("Open over our price (x)", o / qq, [("under 1.3", rng(0, 1.3)), ("1.3-1.6", rng(1.3, 1.6)), ("1.6-2", rng(1.6, 2)), ("2-3", rng(2, 9))])
g = np.array([grp(t) for t in track[ix]])
cut("Track group", g, [(k, (lambda kk: (lambda v: v == kk))(k)) for k in ("busiest 5 tracks", "next 10 tracks", "the rest")])
cut("Field size", field[ix], [("up to 7", rng(0, 8)), ("8-10", rng(8, 11)), ("11-13", rng(11, 14)), ("14+", rng(14, 99))])
cut("Day", wd[ix], [("Saturday", lambda v: v == 5), ("Sunday", lambda v: v == 6), ("Mon-Fri", lambda v: v < 5)])
cut("Distance", dist[ix], [("to 1100m", rng(0, 1101)), ("1101-1400m", rng(1101, 1401)), ("1401-1800m", rng(1401, 1801)), ("1801m+", rng(1801, 1e9))])
cut("Beat BSP?", o / bsp[ix], [("open longer than BSP", lambda v: v > 1.0), ("open same or shorter", lambda v: v <= 1.0)])
print(f"\nopen/BSP on bets: median {np.median(o/bsp[ix]):.2f}x, share longer than BSP {np.mean(o > bsp[ix]):.1%}; winners {int(won[ix].sum())} of {len(ix)}")
# same stakes settled at BSP (no deduction, no commission): is the edge only the price?
plb = np.where(won[ix], B[:, 1] * (bsp[ix] - 1), -B[:, 1]); print(f"same bets at BSP: {plb.sum():+.0f}u on {B[:,1].sum():.0f}u ({plb.sum()/B[:,1].sum():+.1%})")
# top tracks
print("\n### Tracks (10+ bets)\n| track " + HEAD)
for t in sorted(set(track[ix]), key=lambda t: -(track[ix] == t).sum()):
    if (track[ix] == t).sum() >= 10: line(t, B, track[ix] == t)
# bootstrap by race day
days = date[ix]; ud = np.unique(days); rs = np.random.default_rng(7); sums = np.array([B[days == d, 3].sum() for d in ud]); sts = np.array([B[days == d, 1].sum() for d in ud])
bs_ = [(sums[k].sum(), sums[k].sum() / sts[k].sum()) for k in (rs.integers(0, len(ud), len(ud)) for _ in range(4000))]
pls = np.array([x[0] for x in bs_]); rois = np.array([x[1] for x in bs_])
print(f"\nall 2026: {B[:,3].sum():+.0f}u, {B[:,3].sum()/B[:,1].sum():+.1%}; resampling race days: 90% of the time profit lands {np.percentile(pls,5):+.0f}u to {np.percentile(pls,95):+.0f}u, ROI {np.percentile(rois,5):+.1%} to {np.percentile(rois,95):+.1%}; lost money in {np.mean(pls<0):.1%} of resamples")
print(f"race days {len(ud)}, losing days {np.mean(sums<0):.0%}, worst day {sums.min():+.0f}u, best day {sums.max():+.0f}u, biggest single win {B[:,3].max():+.0f}u")
cum = np.cumsum(sums); dd = (np.maximum.accumulate(cum) - cum).max(); print(f"worst run from a peak: -{dd:.0f}u")
# dials
print("\n### Rule dials (profit H1 | H2 | all, ROI all, bets)\n| dial | H1 | H2 | all | ROI | bets |\n|---|---|---|---|---|---|")
def dial(lbl, **kw):
    b_ = qlab.bets(D, p, **kw); d = date[b_[:, 0].astype(int)]; h1 = b_[d < "2026-06-03", 3].sum(); h2 = b_[d >= "2026-06-03", 3].sum()
    print(f"| {lbl} | {h1:+.0f}u | {h2:+.0f}u | {h1+h2:+.0f}u | {(h1+h2)/b_[:,1].sum():+.1%} | {len(b_)} |", flush=True)
for m in (0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.2, 1.3): dial(f"edge needed x{m}", mult=m)
for h in (8, 10, 15, 20, 30): dial(f"rated up to ${h}", hi=h)
for l in (1.6, 2.0, 2.5, 3.0): dial(f"rated from ${l}", lo=l)
for c in (1.5, 2.0, 3.0, 5.0): dial(f"open under {c}x our price", cap=c)
