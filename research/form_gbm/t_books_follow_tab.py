"""The TAB-led spread, scored on 2026: TAB at its open as now; every other bookmaker BetMatic supports (enabled) bets only
the horses TAB's open filled, at its own first price, full stakes (no account restricted). Local only."""
import sys, re, pickle, collections, numpy as np
sys.path.insert(0, "/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b
from t_books_mbl_check14 import idx, norm
BM_ON = """BetDeluxe RobWaterhouse RealBookie PicnicBet WishBet Neds Ladbrokes EliteBet Tabtouch JimmyBet WinnersBet BetRight TAB
Sportsbet PointsBet Colossalbet Palmerbet Unibet VicBet Punt123 MarantelliBet OkeBet ReadyBet SwiftBet BetGold GoldBet BossBet
BetNation Upcoz MidasBet MintBet BaggyBet Betbetbet Betr Ultrabet Betgalaxy Wellbet Puntnow Questbet BetEstate BetProfessor
ChaseBet PremiumBet Juicybet TradieBet LightningBet JungleBet Justbet Betlocal Betfocus Playwest Blondebet Hotbet Noisy Surge
Pulsebet Betchamps TopBet Starsports Bigbet Betblitz Bet777 Puntzone Truebet Titanbet Chromabet Templebet PonyBet Betyoucan
Wizbet Betalpha 123Bet GoldenBet888 GRSBet Betaus Betbuzz Next2go Yesbet Mightybet Boostbet Betjet Betreal Betexpress Allbets
Bearbet Cashcage Pandabet Betzooka Dashbet Ninjabet Betsupreme Betstride Betdash Betlegends Puntx Teambet Millennialbet Betnova
Stablebet Earlycrow Crownbet Epicodds Nextbet Betit Fatbet Ripperbet Xbet Betdragon Betnow Xcelbet Upyago Ballrbet Dafabet
Knucklebet Onlybets Puntsport Riverbet Laserbet Gembet Clubbet Donniebet Betbunker Betraven Businessbet Redbet Roosterbet Betfans
Betaces Capitalbet Mcbet Steakbet Betstation Betjoey Sprintbet Gamblr Betabets Getthejump Betway Betbull Activebet"""
BM_ON = {re.sub(r"[^a-z0-9]", "", x.lower()) for x in BM_ON.split()}
allb = sorted({k[:-6] for v in list(idx.values())[:400000] for k in v if k.endswith("_first")})
OTH = [k for k in allb if k != "tab" and k in BM_ON]
print("bookies with prices that BetMatic supports:", len(OTH), "+ TAB; not on BetMatic:", " ".join(k for k in allb if k not in BM_ON and k != "tab"))
tot = collections.Counter(); stk = collections.Counter(); per_state = {}
for st in ("VIC", "NSW", "QLD", "SA", "WA", "TAS", "NT"):
    ds, pf = (f"out/_ds_oof_{st}.npz", f"ch/{st}/p_oof_blend9.npy") if st == "VIC" else (f"out/_ds_pool_{st}.npz", f"ch/{st}-pool/p_own.npy")
    D = b.load(ds); p = np.load(pf).astype(float); ri = D["race_idx"]
    date = np.asarray(D["date"]).astype(str)[ri]; p = np.where(date >= "2026-01-01", p, np.nan)
    names = np.asarray(D["name"]).astype(str); recs = [idx.get((d, norm(n)), {}) for d, n in zip(date, names)]
    hi = 30.0 if st in ("VIC", "NSW") else 15.0
    def bets(k):
        f = np.array([r.get(f"{k}_first", np.nan) for r in recs], float)
        cov = np.bincount(ri, weights=~np.isfinite(f), minlength=D["n_races"]) == 0
        DD = dict(D); DD["open"] = f; return L.bets(DD, np.where(cov[ri], p, np.nan), lo=1.6, hi=hi, cap=6.0)
    Bt = bets("tab"); filled = set(Bt[:, 0].astype(int)); s_pr = {"tab": Bt[:, 3].sum()}; s_st = {"tab": Bt[:, 1].sum()}
    for k in OTH:
        B = bets(k); B = B[np.isin(B[:, 0].astype(int), list(filled))] if len(B) else B
        s_pr[k] = B[:, 3].sum() if len(B) else 0.0; s_st[k] = B[:, 1].sum() if len(B) else 0.0
    for k in s_pr: tot[k] += s_pr[k]; stk[k] += s_st[k]
    per_state[st] = (s_pr["tab"], sum(v for k, v in s_pr.items() if k != "tab"), sum(s_st.values()))
U = 50
print("\n| state | TAB | other bookies (TAB-filled horses only) | total | turnover |\n|---|---|---|---|---|")
for st, (t, o, s) in per_state.items(): print(f"| {st} | ${t*U:,.0f} | ${o*U:,.0f} | ${(t+o)*U:,.0f} | ${s*U:,.0f} |")
T = sum(v[0] for v in per_state.values()); O = sum(v[1] for v in per_state.values())
print(f"| total | ${T*U:,.0f} | ${O*U:,.0f} | ${(T+O)*U:,.0f} | ${sum(v[2] for v in per_state.values())*U:,.0f} |")
print("\n| bookie | profit | turnover | ROI |\n|---|---|---|---|")
for k, v in sorted(tot.items(), key=lambda kv: -kv[1]): print(f"| {k} | ${v*U:,.0f} | ${stk[k]*U:,.0f} | {100*v/max(stk[k],1):+.0f}% |")
