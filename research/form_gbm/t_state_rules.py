"""A state's own betting rule, from its walk-forward prices: how much edge to ask for, how far the open may sit over
our price, and which tracks. Every candidate is shown in each window so a rule that only worked once is plain to see,
and the choice is checked honestly: the rule picked on the first half of the year alone is scored on the second half,
and the other way round. Totals only. Run t_state_walk.py first.

    python3.13 t_state_rules.py TAG [ROUNDS] [NAME] [STATE] [wide]"""
import sys, numpy as np, statelab as L
tag = sys.argv[1]; rounds = sys.argv[2] if len(sys.argv) > 2 else "4000"; name = sys.argv[3] if len(sys.argv) > 3 else "base"
state = sys.argv[4].upper() if len(sys.argv) > 4 else None
D, F, nm, tag = L.build(f"ds/{tag}.npz", tag, state, wide="wide" in sys.argv)
p = np.load(f"out/wf_{tag}_{name}_{rounds}.npy")
ri = D["race_idx"]; date = np.asarray(D["date"]).astype(str)[ri]; track = np.asarray(D["track"]).astype(str)[ri]
tc = {}
for t in np.asarray(D["track"]).astype(str): tc[t] = tc.get(t, 0) + 1
rank = sorted(tc, key=lambda t: -tc[t]); TR = {"all tracks": None, "15 busiest": set(rank[:15]), "5 busiest": set(rank[:5])}
first = min(date[np.isfinite(p)]); W = [w for w in L.WINS if w[2] > first]
HALF = "2026-06-03" if first < "2026-04-01" else "2026-10-09"       # a short record is split at the later cut

def stats(B):
    d = date[B[:, 0].astype(int)]; out = []
    for _, lo, hi in W:
        m = (d >= lo) & (d < hi); out.append((B[m, 3].sum(), B[m, 1].sum()))
    months = sorted(set(x[:7] for x in date[np.isfinite(p)])); up = sum(B[np.char.startswith(d, mo), 3].sum() > 0 for mo in months) if len(B) else 0
    h1 = B[d < HALF, 3].sum(); h2 = B[d >= HALF, 3].sum()
    return out, up, len(months), h1, h2

rules = {}
for m in (0.95, 1.0, 1.1, 1.2, 1.3):
    for c in (3.0, 5.0, 6.0):       # 6x is the live Victorian ceiling (12 Nov 2026); the yardstick rule here still has the older 3x
        B = L.bets(D, p, mult=m, cap=c); t = track[B[:, 0].astype(int)]
        for tn, ts in TR.items():
            rules[(m, c, tn)] = B if ts is None else B[np.isin(t, list(ts))]
print(f"## {tag}: candidate rules (edge needed, open under N x our price, tracks)\n")
print("| rule | " + " | ".join(w[0] for w in W) + " | bets | months up | every window up |\n|---|" + "---|" * (len(W) + 3))
S = {}
for k, B in rules.items():
    out, up, nmo, h1, h2 = stats(B); S[k] = (out, up, nmo, h1, h2, len(B))
    lbl = ("Victoria's rule: " if k == (0.95, 3.0, "all tracks") else "") + f"edge x{k[0]}, under {k[1]:g}x, {k[2]}"
    print(f"| {lbl} | " + " | ".join(f"{a:+.0f}u ({a/max(b_,1e-9):+.0%})" for a, b_ in out) + f" | {len(B)} | {up}/{nmo} | {'yes' if all(a > 0 for a, _ in out[:-1]) else 'no'} |")
vic = (0.95, 3.0, "all tracks")
def roi(k, which):
    B = rules[k]; d = date[B[:, 0].astype(int)]; m = (d < HALF) if which == 1 else (d >= HALF)
    return B[m, 3].sum(), B[m, 3].sum() / max(B[m, 1].sum(), 1e-9), int(m.sum())
print(f"\n### Honest check of the choice (split at {HALF})")
for pick, test, a, b_ in ((1, 2, "first half", "second half"), (2, 1, "second half", "first half")):
    k = max(S, key=lambda k: roi(k, pick)[0]); r = roi(k, test); v = roi(vic, test)
    print(f"- best rule on the {a} alone: edge x{k[0]}, under {k[1]:g}x, {k[2]}. On the {b_} it made {r[0]:+.0f}u ({r[1]:+.1%}, {r[2]} bets); Victoria's rule made {v[0]:+.0f}u ({v[1]:+.1%}, {v[2]} bets) there.")
ok = [k for k in S if all(a > 0 for a, _ in S[k][0][:-1])] or list(S)
best = max(ok, key=lambda k: S[k][0][-1][0])
print(f"\n### Most profit among rules that were up in every window: edge x{best[0]}, under {best[1]:g}x, {best[2]}")
L.month_table(D, p, B=rules[best], title=f"## {tag}: by month, its own rule (edge x{best[0]}, under {best[1]:g}x, {best[2]})")
L.month_table(D, p, B=rules[vic], title=f"## {tag}: by month, Victoria's rule")
L.month_table(D, p, B=rules[(0.95, 6.0, "all tracks")], title=f"## {tag}: by month, 6x ceiling (edge x0.95, under 6x, all tracks)")
