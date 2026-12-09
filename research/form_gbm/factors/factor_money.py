"""The scan's survivors, checked for money: price-matched A/E (BSP expectation corrected for its own small bias by price
band), and flat 1 unit at BSP after 8% commission, by half and price band. Overlapping factors split apart."""
import numpy as np, sys, re, collections
S = sys.argv[1]
z = np.load(f"{S}/model/ds/model_ds.npz", allow_pickle=False); c = list(z["cols"]); X = z["X"]; col = lambda n: X[:, c.index(n)].astype(float)
ri = z["race_idx"]; nr = ri.max() + 1; date = z["date"][ri]; N = len(ri)
bsp = z["bsp"]; fin = z["finish"]; inv = np.where(bsp > 1, 1 / bsp, np.nan); pb = inv / np.bincount(ri, np.nan_to_num(inv), nr)[ri]
ok = np.isfinite(pb) & (fin > 0); won = (fin == 1).astype(float)
edges = np.array([1, 3, 5, 8, 13, 21, 51, 1e9]); band = np.digitize(bsp, edges) - 1
k = np.array([won[ok & (band == b)].sum() / pb[ok & (band == b)].sum() for b in range(7)]); pc = pb * k[np.clip(band, 0, 6)]
H = [("1st", ok & (date < "2026-03-01")), ("2nd", ok & (date >= "2026-03-01"))]
P = z["P"].astype(float); pf = list(z["past_fields"]); g = lambda n: P[:, :, pf.index(n)]
israce = (g("trial") != 1) & np.isfinite(g("days_before")); rows = np.arange(N); has1 = israce.any(1); j0 = israce.argmax(1)
L = lambda n: np.where(has1, g(n)[rows, j0], np.nan); lf = L("finish"); ldays = L("days_before")
nj = lambda s: re.sub(r"\(.*?\)", "", str(s)).strip().lower()
jk = np.array([nj(x) for x in z["jockey"]]); pj = z["past_jockeys"]; ljk = np.array([nj(pj[i, j0[i]]) if has1[i] else "" for i in range(N)])
jsame = has1 & (ljk != "") & (ljk == jk); jchg = has1 & (ljk != "") & (jk != "") & (ljk != jk)
tloc = np.array([re.sub(r"[^a-z]", "", str(t).lower()) for t in z["training_location"]])
tname = z["track"][ri]; trk = np.array([re.sub(r"[^a-z]", "", str(t).lower().replace(" park", "").replace(" synthetic", "").replace(" hillside", "").replace(" lakeside", "").replace(" heath", "")) for t in z["track"]])[ri]
home = (tloc == trk) & (tloc != ""); going = z["going"][ri]
wetw = np.isin(going, [2, 3]) & (np.nan_to_num(col("f_goingForm_slow_w")) + np.nan_to_num(col("f_goingForm_heavy_w")) >= 1)
habit = col("raw_settle_share"); lead_h = habit <= 0.15; nlead = np.bincount(ri, np.nan_to_num(lead_h.astype(float)), nr)[ri]
rng = np.random.default_rng(0)
def stats(m):
    races = np.unique(ri[m]); w = np.bincount(ri[m], won[m], nr)[races]; e = np.bincount(ri[m], pc[m], nr)[races]
    pl = np.where(won[m] == 1, (bsp[m] - 1) * 0.92, -1.0); s = np.bincount(ri[m], pl, nr)[races]; n = np.bincount(ri[m], minlength=nr)[races]
    I = rng.integers(0, len(races), (500, len(races))); a = w[I].sum(1) / e[I].sum(1); r = s[I].sum(1) / n[I].sum(1)
    return m.sum(), int(w.sum()), w.sum() / e.sum(), np.percentile(a, [5, 95]), s.sum() / n.sum(), np.percentile(r, [5, 95])
G = collections.OrderedDict()
G["Last-start winner, same jockey"] = (lf == 1) & jsame
G["Last-start winner, jockey changed"] = (lf == 1) & jchg
G["Last-start winner, back within 30 days"] = (lf == 1) & (col("daysSinceLastRace") <= 30)
G["Last-start winner, off 31+ days"] = (lf == 1) & (col("daysSinceLastRace") > 30)
G["Trained at today's course"] = home
G["Trained at today's course, not a last-start winner"] = home & ~(lf == 1)
G["Wet track, wet winner before"] = wetw
G["Habitual leader, 3+ leaders in the race (a lay)"] = lead_h & (nlead >= 3)
G["Habitual leader, 2 leaders in the race"] = lead_h & (nlead == 2)
print("| Group | Half | Runners | Won | Won / price-matched BSP (90%) | Back at BSP, per bet (90%) |\n|---|---|---|---|---|---|")
for name, m0 in G.items():
    for hn, hm in H:
        n, w, a, ci, r, rc = stats(np.asarray(m0, bool) & hm)
        print(f"| {name} | {hn} | {n} | {w} | {a:.2f} ({ci[0]:.2f}-{ci[1]:.2f}) | {100*r:+.1f}% ({100*rc[0]:+.0f}% to {100*rc[1]:+.0f}%) |")
print("\nBy price, both halves pooled (back at BSP, 8% commission)")
print("| Group | under $5 | $5-$13 | $13+ |\n|---|---|---|---|")
for name in ("Last-start winner, same jockey", "Trained at today's course", "Wet track, wet winner before", "Habitual leader, 3+ leaders in the race (a lay)"):
    cells = []
    for lo, hi in ((1, 5), (5, 13), (13, 1e9)):
        n, w, a, ci, r, rc = stats(np.asarray(G[name], bool) & ok & (bsp >= lo) & (bsp < hi)); cells.append(f"{100*r:+.1f}% ({n} bets, {100*rc[0]:+.0f}% to {100*rc[1]:+.0f}%)")
    print(f"| {name} | " + " | ".join(cells) + " |")
print("\nTrained at today's course, by course (both halves; courses with 300+ such runners)")
print("| Course | Runners | Won | Won / price-matched BSP |\n|---|---|---|---|")
for t, n_ in collections.Counter(tname[home & ok]).most_common(12):
    if n_ < 300: continue
    m = home & ok & (tname == t); print(f"| {t} | {m.sum()} | {int(won[m].sum())} | {won[m].sum()/pc[m].sum():.2f} |")
m = ~home & ok & (tloc != ""); print(f"| Everyone trained elsewhere | {m.sum()} | {int(won[m].sum())} | {won[m].sum()/pc[m].sum():.2f} |")
