"""Part 3: the live model's own prices through the backtest's bet rule, then which live rule stopped each bet that is not in the live book."""
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("/home/user/fk-model/research/form_gbm/t_live_v_backtest2.py").read())
f=np.array([r.get("tab_first",np.nan) for r in recs],float); cov=np.bincount(ri,weights=~np.isfinite(f),minlength=D["n_races"])==0; DD=dict(D); DD["open"]=f; ok=np.isin(ri,list(SR))
def go(pp):
    x=L.bets(DD,np.where(cov[ri]&ok,pp,np.nan),mult=.95,lo=1.6,hi=30.,cap=6.); qq=1/np.where(np.isfinite(pp)&(pp>0),pp,np.nan); ib=np.isfinite(qq)&(qq>=1.6)&(qq<=30); o=np.lexsort((np.where(ib,qq,np.inf),ri)); ps=np.zeros(len(pp),int); ps[o]=np.arange(len(pp))-st[ri[o]]; return x[(ib&(ps<3))[x[:,0].astype(int)]],qq
def ex(P):
    fs=set(); fu={}
    for g in sorted(glob.glob(LB+P+"-*first-starters.json"),key=os.path.getmtime): fs=set(json.load(open(g)))
    for g in sorted(glob.glob(LB+P+"-*first-up-blocks.json"),key=os.path.getmtime): fu=json.load(open(g))
    nk=lambda k: (int(k.split("|")[0]),norm(k.split("|")[1])); return {nk(k) for k in fs},{nk(k):v for k,v in fu.items()}
X3,q3=go(p3); H=collections.defaultdict(collections.Counter); C={}; keys=set()
OBL={k:None for k in BIG}
def obk(k):
    g=np.array([r.get(k+"_first",np.nan) for r in recs],float); cv=np.bincount(ri,weights=~np.isfinite(g),minlength=D["n_races"])==0; E2=dict(D); E2["open"]=g; return {int(x[0]):x for x in L.bets(E2,np.where(cv[ri]&ok,p3,np.nan),mult=.95,lo=1.6,hi=30.,cap=6.)}
OBL={k:obk(k) for k in BIG}
for i,u,o,pl in X3:
    i=int(i); d=date[i]; key=(d,norm(nm[i])); keys.add(key); P=sheets[(d,sl(trk[i]))][0]; r=LV.get(key); ul=pll=0
    if P[0] not in C: C[P[0]]=ex(P[0])
    fs,fu=C[P[0]]; k2=(EN[P[0]][key[1]][0],key[1]) if key[1] in EN[P[0]] else None; O,V,X=live(*P); lo_=O.get(key[1]); blk=fu.get(k2,"")
    if r: g="on live"; ul,pll=r["units"],r["pl"]
    elif X.get(key[1],(0,0))[1]: g="scratched in live file"
    elif q3[i]>15 and d<"2026-12-21": g="our price $15 to $30 (not allowed live until 21 Dec)"
    elif k2 in fs: g="first starter rule"
    elif blk and not blk.startswith("EARLY"): g="first-up rule"
    elif blk and o>15: g="EARLY runner over $15"
    elif sl(trk[i]) in ("flemington","caulfield","mooneevalley","sandown"): g="metro rules (20% lean, $12 cap)"
    elif lo_ and o<min(a[0] for a in lo_): g="live minimum higher (forecast blend)" 
    elif lo_ and o>max(a[1] for a in lo_): g="over the live maximum (3x ceiling to 12 Nov)"
    elif not lo_: g="no order: race or horse left off the sheet"
    else: g="open price in the live file was lower"
    c=H[g]; c["n"]+=1; c["u"]+=u; c["pl"]+=pl; c["ul"]+=ul; c["pll"]+=pll; c["w"]+=fin[i]==1; c["xw"]+=1/bsp[i]
    for k in BIG: c[k]+=OBL[k][i][1] if i in OBL[k] else 0
T=sum(c["u"] for c in H.values()); print(f"live prices through the backtest rule: {len(X3)} bets {T:.0f}u {sum(c['pl'] for c in H.values()):+.0f}u")
for g,c in sorted(H.items(),key=lambda x:-x[1]["u"]): print(f"{g:52} {c['n']:3} bets {c['u']:6.1f}u {c['u']/T:4.0%} P/L {c['pl']:+7.1f}u won {c['w']} BSP exp {c['xw']:.1f} | live {c['ul']:.0f}u {c['pll']:+.0f}u | spor {c['sportsbet']/c['u']:.0%} neds {c['neds']/c['u']:.0%} pb {c['pointsbet']/c['u']:.0%} uni {c['unibet']/c['u']:.0%} betr {c['betr']/c['u']:.0%}")
Z=[r for k,r in LV.items() if k not in keys]; print("live only",len(Z),round(sum(r["units"] for r in Z)),round(sum(r["pl"] for r in Z)))
import pickle; pickle.dump([(date[int(i)],trk[int(i)],nm[int(i)],u,o,pl) for i,u,o,pl in X3],open("lvb3.pkl","wb"))
