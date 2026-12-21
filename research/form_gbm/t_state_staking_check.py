"""Staking and value check per state, 2026, on each state's current full-recipe out-of-fold prices. Local only.
    PYTHONPATH=.../form_gbm python3.13 staking_check.py VIC NSW QLD WA SA TAS NT
A) calibration: by our price band, winners against what our price and Betfair SP said (every 2026 runner)
B) the bets the rule makes, cut by our price, by edge (open / our price) and by stake size: staked, profit, ROI,
   profit Betfair SP expects (stake x ((open-1)(1-DED) q - (1-q)), q = Betfair SP chance)
C) outside the rule: our price $1.30-$1.60 and $15-$30 with the same staking (lo/hi widened), those bets only."""
import sys, numpy as np
sys.path.insert(0, "/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b

def row(lab, B, q, won):
    if not len(B): return f"| {lab} | 0 | | | | | |"
    i = B[:, 0].astype(int); s = B[:, 1]; o = B[:, 2]
    exp = (s * ((o - 1) * (1 - L.DED) * q[i] - (1 - q[i]))).sum()
    return (f"| {lab} | {len(B)} | {s.sum():.0f}u | {B[:,3].sum():+.0f}u | {100*B[:,3].sum()/s.sum():+.1f}% | {exp:+.0f}u "
            f"| {won[i].sum():.0f} / {q[i].sum():.1f} |")

for st in sys.argv[1:]:
    D = b.load(f"out/_ds_oof_{st}.npz"); p = np.load(f"ch/{st}/p_oof_blend9.npy")
    date = np.asarray(D["date"]).astype(str)[D["race_idx"]]; p = np.where(date >= "2026-01-01", p, np.nan)
    q = np.asarray(D["q"], float); won = np.asarray(D["finish"], float) == 1
    print(f"\n## {st}\n\nA) Our prices against results, every 2026 runner\n\n| our price | runners | won | our price said | Betfair SP said | won / ours |\n|---|---|---|---|---|---|")
    ok = np.isfinite(p) & (q > 0); pr = 1 / np.where(ok, p, 1)
    for lo, hi in ((1, 2), (2, 3), (3, 5), (5, 8), (8, 12), (12, 20), (20, 50), (50, 1e9)):
        m = ok & (pr >= lo) & (pr < hi)
        if m.sum(): print(f"| ${lo:g}-{'$'+format(hi,'g') if hi < 1e9 else 'up'} | {m.sum()} | {won[m].sum()} | {p[m].sum():.1f} | {q[m].sum():.1f} | {won[m].sum()/p[m].sum():.2f} |")
    B = L.bets(D, p, cap=6.0); i = B[:, 0].astype(int); our = 1 / p[i]; edge = B[:, 2] / our
    H = "| bets | staked | profit | ROI | profit Betfair SP expects | winners / Betfair SP expected |\n|---|---|---|---|---|---|---|"
    print(f"\nB) The rule's bets (6x ceiling)\n\n| | {H[2:]}"); print(row("all", B, q, won))
    for lab, m in [(f"our ${a:g}-${c:g}", (our >= a) & (our < c)) for a, c in ((1.6, 3), (3, 5), (5, 8), (8, 15.01))] + \
                  [(f"open {a:g}-{c:g}x ours", (edge >= a) & (edge < c)) for a, c in ((1, 1.3), (1.3, 1.6), (1.6, 2), (2, 3), (3, 6.01))] + \
                  [(f"stake {a:g}-{c:g}u", (B[:, 1] >= a) & (B[:, 1] < c)) for a, c in ((0, 1), (1, 2), (2, 4), (4, 99))]:
        print(row(lab, B[m], q, won))
    print(f"\nC) Outside the rule, same staking\n\n| | {H[2:]}")
    lo_ = L.bets(D, p, lo=1.3, hi=1.6, cap=6.0); hi_ = L.bets(D, p, lo=15.0, hi=30.0, cap=6.0)
    print(row("our $1.30-$1.60", lo_, q, won)); print(row("our $15-$30", hi_[1 / p[hi_[:, 0].astype(int)] > 15.0] if len(hi_) else hi_, q, won))
