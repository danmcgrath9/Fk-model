"""Why live turnover is under the backtest's (founder, 31 Dec 2026): Victoria 2 Nov to 19 Dec, bet by bet. Run in scratch own/.
Every backtest bet at TAB's first price is looked for in the live sheet of record; every live bet in the backtest."""
import sys,os,re,csv,glob,json,collections,numpy as np
R="/home/user/fk-model/research/form_gbm"; sys.path.insert(0,R); S="/tmp/claude-0/s/108683065754/scratchpad/own/"; os.chdir(S); sys.path.insert(0,S)
import statelab as L, bench as b, running_record as rr, stake_rule
from books_check14 import idx, norm, METRO
LB="/home/user/fk-model/data/live_bets/"; LO,HI=(sys.argv[1:3]+["2026-11-02","2026-12-19"])[:2] if len(sys.argv)>2 else ("2026-11-02","2026-12-19")
D=b.load("out/_ds_oof_VIC.npz"); p=np.load("ch/VIC/p_oof_blend9.npy").astype(float); ri=D["race_idx"]; date=np.asarray(D["date"]).astype(str)[ri]; trk=np.asarray(D["track"]).astype(str)[ri]
p=np.where((date>=LO)&(date<=HI),p,np.nan); nm=np.asarray(D["name"]).astype(str); recs=[idx.get((d,norm(n)),{}) if LO<=d<=HI else {} for d,n in zip(date,nm)]
q0=1/np.where(np.isfinite(p)&(p>0),p,np.nan); inb=np.isfinite(q0)&(q0>=1.6)&(q0<=30); o2=np.lexsort((np.where(inb,q0,np.inf),ri)); pos=np.zeros(len(p),int); st=np.r_[0,np.cumsum(np.bincount(ri,minlength=D["n_races"]))[:-1]]; pos[o2]=np.arange(len(p))-st[ri[o2]]; top3=inb&(pos<3)
def bets(k):
    f=np.array([r.get(k+"_first",np.nan) for r in recs],float); cov=np.bincount(ri,weights=~np.isfinite(f),minlength=D["n_races"])==0; DD=dict(D); DD["open"]=f
    return L.bets(DD,np.where(cov[ri],p,np.nan),mult=.95,lo=1.6,hi=30.,cap=6.)
B=bets("tab"); print("backtest, all rated horses",len(B),round(B[:,1].sum(),1)); B=B[top3[B[:,0].astype(int)]]
BIG=["sportsbet","neds","ladbrokes","pointsbet","unibet","betr","palmerbet"]; OB={k:{int(x[0]):x for x in bets(k)} for k in BIG}
slug=lambda t: re.sub(r"[^a-z]","",t.lower()); AL={"yarravalley":"yarraglen","sandownlakeside":"sandown","sandownhillside":"sandown"}
sl=lambda t: AL.get(slug(t),slug(t))
sheets=collections.defaultdict(list)
for f in glob.glob(LB+"2026-*-results.txt"):
    P=os.path.basename(f)[:-12]; sh=rr.sheet_for(P)
    if LO<=P[:10]<=HI: sheets[(P[:10],sl(P[11:]))].append((P,sh if os.path.exists(sh) else None))
cache={}
def live(P,sh):
    if P in cache: return cache[P]
    O=collections.defaultdict(list)
    if sh:
        for o in csv.DictReader(open(sh)): O[norm(o["horse"])].append((float(o["min_odds"]),float(o["max_odds"] or 1e9),float(o["stake_units"]),float(o["our_price"] or 0)))
    V={}
    for f in sorted(glob.glob(LB+P+"-*-v6.json"),key=os.path.getmtime):
        for r in json.load(open(f)): V[norm(r["horse"])]=1/max(r.get("p_model",r["p"]),1e-9)
    X={}
    for l in open(LB+P+"-prices.txt") if os.path.exists(LB+P+"-prices.txt") else []:
        pa=[x.strip() for x in l.split("#")[0].split(",")]
        if len(pa)>=3 and pa[0].isdigit(): sc=pa[2].upper().startswith("SCR"); fk,tab=(None,None) if sc else rr.parse_opens(", ".join(pa[3:])); X[norm(pa[1])]=(rr.book_open(fk,tab),sc)
    cache[P]=(O,V,X); return cache[P]
LV={(r["date"],norm(r["horse"])):r for r in rr.open_book() if LO<=r["date"]<=HI and r["result"]!="void"}
G=collections.defaultdict(lambda:collections.Counter()); used=set(); ratio=[]; pr=[]
def note(g,i,u,pl,ul=0,pll=0):
    c=G[g]; c["n"]+=1; c["bt"]+=u; c["btpl"]+=pl; c["lv"]+=ul; c["lvpl"]+=pll
    if i is not None:
        for k in BIG:
            if i in OB[k]: c[k]+=OB[k][i][1]
for i,u,o,pl in B:
    i=int(i); key=(date[i],norm(nm[i])); r=LV.get(key)
    if r: used.add(key); note("in both",i,u,pl,r["units"],r["pl"]); O=live(*sheets[(date[i],sl(trk[i]))][0]) if sheets.get((date[i],sl(trk[i]))) else None; pr.append((q0[i],(O[1].get(key[1]) if O else None))); continue
    M=sheets.get((date[i],sl(trk[i])))
    if not M: note("no live sheet for that meeting",i,u,pl); continue
    O,V,X=live(*M[0]); h=key[1]; lo_=O.get(h); lp=V.get(h); x=X.get(h,(None,None))
    if x[1]: note("scratched in the live file",i,u,pl)
    elif lo_:
        mn=min(a[0] for a in lo_); mx=max(a[1] for a in lo_); lop=x[0]
        if lop is None: note("live file has no open",i,u,pl)
        elif lop<mn and o>=mn: note("live file's open lower than Betwatch's",i,u,pl)
        elif o<mn: note("live minimum above the open (our live price longer)",i,u,pl); pr.append((q0[i],lp))
        elif o>mx: note("open over the live maximum (caps)",i,u,pl)
        else: note("other: order there",i,u,pl)
    elif lp is None: note("horse not in the live prices",i,u,pl)
    elif lp>30: note("live price over $30",i,u,pl)
    else: note("rated, but no order sent (blocks, top 3, EARLY)",i,u,pl); pr.append((q0[i],lp))
T=sum(c["bt"] for c in G.values())
print(f"\nBACKTEST {len(B)} bets {T:.0f}u | LIVE {len(LV)} bets {sum(r['units'] for r in LV.values()):.0f}u")
for g,c in sorted(G.items(),key=lambda x:-x[1]["bt"]): print(f"{g:52} {c['n']:4} bt {c['bt']:6.1f}u {c['bt']/T:4.0%} pl {c['btpl']:+7.1f} | live {c['lv']:6.1f}u {c['lvpl']:+7.1f} | others' share "+" ".join(f"{k[:4]} {c[k]/c['bt']:.0%}" for k in BIG))
W=collections.Counter(); ix={(d,norm(n)):i for i,(d,n) in enumerate(zip(date,nm)) if LO<=d<=HI}
al={int(x[0]) for x in bets("tab")}
for k,r in LV.items():
    if k in used: continue
    i=ix.get(k); g="not in the backtest data" if i is None else "no TAB price in backtest file" if not np.isfinite(recs[i].get("tab_first",np.nan)) else "outside the backtest's top 3" if i in al else "backtest price too long or open lower"
    W[g,"n"]+=1; W[g,"u"]+=r["units"]; W[g,"pl"]+=r["pl"]
print("\nLIVE ONLY"); [print(f"  {g:42} {W[g,'n']:3} {W[g,'u']:6.1f}u {W[g,'pl']:+.1f}") for g in {a for a,_ in W}]
a=np.array([(x,y) for x,y in pr if y]); print("\nour price, live / backtest: median ratio on backtest bets",np.round(np.median(a[:,1]/a[:,0]),3),"share longer live",np.round(np.mean(a[:,1]>a[:,0]),2),len(a))
