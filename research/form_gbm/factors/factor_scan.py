"""Wide factor scan (10 Dec 2026, founder: "Surely can run more test thinking of things"). Every factor is defined once,
from pre-race information only, before looking at its result. For each: winners / BSP-implied winners and winners / OUR
out-of-fold price's implied winners, in the first half (Jul 2025 - Feb 2026) and the second (Mar - Oct 2026), 90% ranges by
resampling races. "Beats BSP" / "model gap" only if BOTH halves' ranges sit on the same side of 1.00. A control of 400
random groups shows how many factors would pass by luck."""
import numpy as np, sys, re, collections
S = sys.argv[1]
z = np.load(f"{S}/model/ds/model_ds.npz", allow_pickle=False); c = list(z["cols"]); X = z["X"]
col = lambda n: X[:, c.index(n)].astype(float)
ri = z["race_idx"]; nr = ri.max() + 1; date = z["date"][ri]; N = len(ri)
bsp = z["bsp"]; fin = z["finish"]; inv = np.where(bsp > 1, 1 / bsp, np.nan)
pb = inv / np.bincount(ri, np.nan_to_num(inv), nr)[ri]; pm = np.load(f"{S}/model/p_oof_blend9.npy")
ok = np.isfinite(pb) & np.isfinite(pm) & (fin > 0); won = (fin == 1).astype(float)
H = [ok & (date < "2026-03-01"), ok & (date >= "2026-03-01")]
P = z["P"].astype(float); pf = list(z["past_fields"]); g = lambda n: P[:, :, pf.index(n)]
israce = (g("trial") != 1) & np.isfinite(g("days_before")); rows = np.arange(N)
has1 = israce.any(1); j0 = israce.argmax(1)
rk = np.cumsum(israce, 1); second = israce & (rk == 2); has2 = second.any(1); j1 = second.argmax(1)
L = lambda n: np.where(has1, g(n)[rows, j0], np.nan); L2 = lambda n: np.where(has2, g(n)[rows, j1], np.nan)
field = z["field"][ri].astype(float); dist = z["distance"][ri].astype(float); going = z["going"][ri]
code = np.array([r.split("_")[0] for r in z["race_id"]])[ri]
pid = z["past_race_ids"]; lcode = np.array([pid[i, j0[i]].rsplit("_", 2)[0] if has1[i] and pid[i, j0[i]].count("_") >= 2 else "" for i in range(N)])
METRO = {"FLEM", "CAUL", "CAUH", "M V", "SANL", "SANH"}; VIC = set(code)
t_metro = np.isin(code, list(METRO)); l_metro = np.isin(lcode, list(METRO)); l_vic = np.isin(lcode, list(VIC)); l_known = lcode != ""
nj = lambda s: re.sub(r"\(.*?\)", "", str(s)).strip().lower()
jk = np.array([nj(x) for x in z["jockey"]]); pj = z["past_jockeys"]; ljk = np.array([nj(pj[i, j0[i]]) if has1[i] else "" for i in range(N)])
jchg = has1 & (ljk != "") & (jk != "") & (ljk != jk); jsame = has1 & (ljk != "") & (ljk == jk)
jwin = col("jockeyForm_lastTwelveMonthWinPercentage")
lf, lrun, lmar, lset, lp4, lbsp, ldist, lgo, ldays = L("finish"), L("runners"), L("margin"), L("settle"), L("pos400"), L("bsp"), L("distance"), L("going_band"), L("days_before")
lw = L("weight"); wt = col("weight"); days = col("daysSinceLastRace"); starts = col("raw_race_starts"); wins = col("f_careerForm_w")
habit = col("raw_settle_share"); lead_h = habit <= 0.15; nlead = np.bincount(ri, np.nan_to_num(lead_h.astype(float)), nr)[ri]
smp = col("sm_predicted_position")
def rank_in_race(v):
    out = np.full(N, np.nan); o = np.lexsort((-np.nan_to_num(v, nan=-1e9), ri)); r = ri[o]
    st = np.r_[0, np.flatnonzero(np.diff(r)) + 1]; pos = np.arange(N) - np.repeat(st, np.diff(np.r_[st, N])); out[o] = pos + 1
    return np.where(np.isfinite(v), out, np.nan)
r_neu, r_last, r_peak, r_l600 = rank_in_race(col("rating_neural")), rank_in_race(col("raw_last")), rank_in_race(col("raw_peak")), rank_in_race(col("raw_last600"))
bar = col("barrier"); bshare = (bar - 1) / np.maximum(field - 1, 1); tloc = np.array([re.sub(r"[^a-z]", "", str(t).lower()) for t in z["training_location"]])
trk = np.array([re.sub(r"[^a-z]", "", str(t).lower().replace(" park", "").replace(" synthetic", "").replace(" hillside", "").replace(" lakeside", "").replace(" heath", "")) for t in z["track"]])[ri]
F = collections.OrderedDict()
F["Last start: won"] = lf == 1
F["Last start: 2nd or 3rd"] = (lf >= 2) & (lf <= 3)
F["Last start: beaten favourite (BSP $3 or less, lost)"] = (lbsp <= 3) & (lf > 1)
F["Last start: beaten under a length"] = (lf > 1) & (lmar <= 1)
F["Last start: beaten 8+ lengths"] = lmar >= 8
F["Last start: ran on (gained 4+ spots from the 400m)"] = (lp4 - lf) >= 4
F["Last start: led and weakened to 4th or worse"] = (lset == 1) & (lf >= 4)
F["Last start: led and won"] = (lset == 1) & (lf == 1)
F["Last start: was $20+ and ran top 3"] = (lbsp >= 20) & (lf <= 3)
F["Won last two"] = (lf == 1) & (L2("finish") == 1)
F["Last start in town, today in the country"] = l_metro & ~t_metro
F["Last start in the country, today in town"] = l_known & l_vic & ~l_metro & t_metro
F["Last start interstate"] = l_known & ~l_vic
F["Weight down 2kg+ on last start"] = (lw > 40) & (wt - lw <= -2)
F["Weight up 2kg+ on last start"] = (lw > 40) & (wt - lw >= 2)
F["Topweight (60kg+)"] = wt >= 60
F["Light weight (54kg or less)"] = (wt > 40) & (wt <= 54)
F["Jockey change from last start"] = jchg
F["Jockey change to a 15%+ winner"] = jchg & (jwin >= 15)
F["Jockey change to an under-7% winner"] = jchg & (jwin < 7)
F["Same jockey as last start"] = jsame
F["Same jockey after a last-start win"] = jsame & (lf == 1)
F["Jockey's only ride at the meeting"] = col("jockeysOnlyRideAtMeeting") == 1
F["Trainer's only runner at the meeting"] = col("trainersOnlyRaceAtMeeting") == 1
F["Trained at today's course"] = (tloc == trk) & (tloc != "")
F["First time at the course"] = (col("f_trackForm_s") == 0) & (starts > 0)
F["Course winner"] = col("f_trackForm_w") >= 1
F["Course-and-distance winner"] = col("f_trackAndDistanceForm_w") >= 1
F["First time at the trip"] = (col("raw_dist_starts") == 0) & (starts > 0)
F["Distance winner"] = col("raw_dist_wins") >= 1
F["Wet track (soft/heavy) and a wet winner before"] = np.isin(going, [2, 3]) & (col("f_goingForm_slow_w") + col("f_goingForm_heavy_w") >= 1)
F["Wet track, never raced on wet"] = np.isin(going, [2, 3]) & (col("f_goingForm_slow_s") + col("f_goingForm_heavy_s") == 0) & (starts >= 3)
F["Last start on wet, today on good, beaten 5+ last start"] = (lgo >= 3) & (going == 1) & (lmar >= 5)
F["Synthetic today, synthetic winner before"] = (going == 4) & (col("f_goingForm_synthetic_w") >= 1)
F["Back within 7 days"] = (days >= 0) & (days <= 7)
F["Back in 8-14 days"] = (days > 7) & (days <= 14)
F["Off 36-59 days (freshened)"] = (days >= 36) & (days < 60)
F["Off 180+ days"] = days >= 180
F["Third-up"] = col("raceInPrep") == 3
F["Deep in a prep (7th run or more)"] = col("raceInPrep") >= 7
F["Won within 30 days"] = (col("daysSinceLastWin") > 0) & (col("daysSinceLastWin") <= 30)
F["No win for 365+ days (has won before)"] = (col("daysSinceLastWin") >= 365) & (wins >= 1)
F["Maiden after 10+ starts"] = (wins == 0) & (starts >= 10)
F["Lightly raced (1-3 starts), placed last start"] = (starts >= 1) & (starts <= 3) & (lf <= 3)
F["Two-year-old"] = col("raw_age") == 2
F["Three-year-old"] = col("raw_age") == 3
F["Seven or older"] = col("raw_age") >= 7
F["Predicted leader (Form King speed map)"] = smp == 1
F["Only habitual leader in the race"] = lead_h & (nlead == 1)
F["Habitual leader, 3+ leaders in the race"] = lead_h & (nlead >= 3)
F["Backmarker, no more than 1 leader in the race"] = (habit >= 0.7) & (nlead <= 1)
F["Backmarker, 3+ leaders in the race"] = (habit >= 0.7) & (nlead >= 3)
F["Habitual leader from a wide barrier (field 10+)"] = lead_h & (bshare >= 0.7) & (field >= 10)
F["Backmarker from an inside barrier (field 10+)"] = (habit >= 0.7) & (bshare <= 0.3) & (field >= 10)
F["Barrier 1"] = bar == 1
F["Outside barrier, sprint (1200m or less), field 12+"] = (bshare >= 0.8) & (dist <= 1200) & (field >= 12)
F["Top-rated in the race (Form King's neural rating)"] = r_neu == 1
F["Best last-start rating in the race"] = r_last == 1
F["Best peak rating in the race"] = r_peak == 1
F["Fastest last 600m last start in the race, did not win it"] = (r_l600 == 1) & (lf > 1)
F["Rating trending up (top 10% slope)"] = col("raw_trend_slope") >= np.nanpercentile(col("raw_trend_slope"), 90)
F["Rating trending down (bottom 10% slope)"] = col("raw_trend_slope") <= np.nanpercentile(col("raw_trend_slope"), 10)
F["Well below its peak last start (10+ points)"] = (col("raw_peak") - col("raw_last")) >= 10
F["Beat the market's expectation last start (top 10%)"] = col("raw_beat_market_last") >= np.nanpercentile(col("raw_beat_market_last"), 90)
F["Backed last start (firmed 25%+) and lost"] = (col("fl_last_move") <= -0.25) & (lf > 1)
F["Drifted last start (50%+) and ran top 3"] = (col("fl_last_move") >= 0.5) & (lf <= 3)
F["Backed in 3+ of its last 5"] = col("fl_n_backed5") >= 3
F["Trialled since its last race"] = col("trialled_recently") == 1
F["No cover last start"] = col("no_cover") == 1
F["Dual acceptor"] = col("dualAcceptor") == 1
F["Emergency that gained a run"] = col("emergency") > 0
F["Has raced over jumps"] = col("f_hurdleForm_s") + col("f_steepleForm_s") >= 1
for gname, lab in (("tongue", "Tongue tie"), ("winkers", "Winkers"), ("visors", "Visors"), ("earmuffs", "Ear muffs"), ("pacifier", "Pacifiers"),
                   ("bandages", "Bandages"), ("lugging", "Lugging bit"), ("noseroll", "Nose roll")):
    F[f"{lab} on first time"] = col(f"gd_{gname}_on1") == 1
F["Two or more gear items off"] = col("gd_n_off") >= 2
rng = np.random.default_rng(0)
def ae(m, ptab, B=300):
    races = np.unique(ri[m])
    if len(races) < 30: return None
    w = np.bincount(ri[m], won[m], nr)[races]; e = np.bincount(ri[m], ptab[m], nr)[races]
    I = rng.integers(0, len(races), (B, len(races))); bs = w[I].sum(1) / e[I].sum(1)
    return w.sum(), e.sum(), w.sum() / e.sum(), np.percentile(bs, 5), np.percentile(bs, 95)
def verdict(a, b):
    if a is None or b is None: return ""
    return "ABOVE" if a[3] > 1 and b[3] > 1 else "BELOW" if a[4] < 1 and b[4] < 1 else ""
res = []
print("| Factor | Runners | vs BSP 1st | vs BSP 2nd | BSP | vs ours 1st | vs ours 2nd | Ours |\n|---|---|---|---|---|---|---|---|")
fm = lambda a: "n/a" if a is None else f"{a[2]:.2f} ({a[3]:.2f}-{a[4]:.2f})"
for name, m0 in F.items():
    m0 = np.asarray(m0, bool) & ok
    b1, b2, o1, o2 = ae(m0 & H[0], pb), ae(m0 & H[1], pb), ae(m0 & H[0], pm), ae(m0 & H[1], pm)
    vb, vo = verdict(b1, b2), verdict(o1, o2); res.append((name, m0.sum(), vb, vo))
    print(f"| {name} | {m0.sum()} | {fm(b1)} | {fm(b2)} | {vb} | {fm(o1)} | {fm(o2)} | {vo} |", flush=True)
# control: random groups of the same sizes as the real factors
sizes = [r[1] for r in res if r[1] >= 300]; nb = no = 0; T = 400
for t in range(T):
    k = sizes[t % len(sizes)]; m0 = np.zeros(N, bool); m0[rng.choice(np.where(ok)[0], k, replace=False)] = True
    nb += verdict(ae(m0 & H[0], pb, 200), ae(m0 & H[1], pb, 200)) != ""; no += verdict(ae(m0 & H[0], pm, 200), ae(m0 & H[1], pm, 200)) != ""
print(f"\n{len(res)} factors. Pass vs BSP: {sum(1 for r in res if r[2])}; pass vs ours: {sum(1 for r in res if r[3])}.")
print(f"Control, {T} random groups: {nb} pass vs BSP ({100*nb/T:.1f}%), {no} vs ours ({100*no/T:.1f}%) -> by luck, about {len(res)*nb/T:.1f} and {len(res)*no/T:.1f} of {len(res)} would pass.")
