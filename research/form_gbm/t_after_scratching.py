"""Founder, 31 Dec 2026: "if there are scratchings the race should be re-run ... and there's a bet sitting there we should take it".
2026 races, TAB's 9am price on race day, chances spread over the horses left. A late bet is one the rule takes at 9am that was
NOT a bet at the open. Races that lost a horse between the open and 9am are set against races that lost none.
The runners' share of the book tells which races had lost horses at each time (same method as t_open_field.py).
Run in scratch own/ with the states as arguments. Totals only."""
import sys,collections,numpy as np
sys.path.insert(0,"/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b, books_check14 as bc
norm=bc.norm; RC=collections.defaultdict(list); WH={}
for k,v in bc.BK.items():
    if k[0]>="2026-01-01": RC[k[:4]].append((k[4],v)); WH[(k[0],k[4])]=k[:4]
G=collections.defaultdict(list)
for st in sys.argv[1:]:
    ds,pf=("out/_ds_oof_VIC.npz","ch/VIC/p_oof_blend9.npy") if st=="VIC" else ((f"out/_ds_tune_{st}.npz",f"ch/{st}-tune/p_own.npy") if st in("NSW","WA","TAS","SA","NT") else (f"out/_ds_pool_{st}.npz",f"ch/{st}-pool/p_own.npy"))
    D=b.load(ds); p=np.load(pf).astype(float); ri=D["race_idx"]; nR=D["n_races"]; date=np.asarray(D["date"]).astype(str)[ri]; p=np.where(date>="2026-01-01",p,np.nan); N=[norm(x) for x in np.asarray(D["name"]).astype(str)]
    recs=[bc.idx.get((d,n),{}) if d>="2026-01-01" else {} for d,n in zip(date,N)]; hi=30. if st in("VIC","NSW") else 15.; ed=.9975 if st in("QLD","WA") else .9025
    op=np.array([r.get("tab_first",np.nan) for r in recs],float); t9=np.array([r.get("tab_0900",np.nan) for r in recs],float); tm=np.array([r.get("tab_min",np.nan) for r in recs],float)
    byr=collections.defaultdict(list); [byr[r].append(i) for i,r in enumerate(ri) if date[i]>="2026-01-01"]
    full=[]; info={}
    for r,I in byr.items():
        if not(np.isfinite(op[I]).all() and np.isfinite(t9[I]).all() and (t9[I]>1).all()): continue
        key=collections.Counter(WH.get((date[i],N[i])) for i in I).most_common(1)[0][0]
        if key is None: continue
        ran={N[i] for i in I}; t0=np.median(tm[I]); ex=[v for n,v in RC[key] if n not in ran and v.get("tab_first",0)>1.01 and v.get("tab_min",1e9)<=t0+10]
        a,c=(1/op[I]).sum(),(1/t9[I]).sum(); info[r]=(I,a,c,len(ex)); 
        if not ex: full.append((a,c))
    if not full: print(st,"no full races"); continue
    A,C=np.median(np.array(full),0); fo=np.ones(len(p)); f9=np.ones(len(p)); ok=np.zeros(len(p),bool); lost=np.zeros(len(p))
    for r,(I,a,c,n) in info.items():
        ok[I]=True
        if n: fo[I]=min(1,a/A); f9[I]=min(1,c/C)
        lost[I]=0 if not n else max(0,f9[I[0]]-fo[I[0]])
    def run(o,f): DD=dict(D); DD["open"]=o; return L.bets(DD,np.where(ok,p*f,np.nan),mult=ed,lo=1.6,hi=hi,cap=6.)
    B0=run(op,fo); B=run(t9,f9); was=set(B0[:,0].astype(int)) if len(B0) else set(); bsp=np.asarray(D["bsp"],float)
    print(st,f"races {len(info)}, normal book open {A:.2f} 9am {C:.2f}; open bets {len(B0)} {B0[:,1].sum():.0f}u {B0[:,3].sum():+.0f}u",flush=True)
    for x in B:
        i=int(x[0]); 
        if i in was: continue
        g="none out" if lost[i]<.03 and f9[i]>.97 else "horse out 3-10%" if lost[i]>=.03 and lost[i]<.10 and f9[i]>.97 else "horse out 10%+" if lost[i]>=.10 and f9[i]>.97 else "still losing horses"
        mv="drifted" if t9[i]>op[i]*1.0001 else "same or shorter"
        q=1/bsp[i] if bsp[i]>1 and bsp[i]<2 else bsp[i]; G[(g,mv)].append((st,date[i],x[1],x[3],x[2],bsp[i]))
print()
for k in sorted(G):
    for lab,sel in(("all",lambda z:True),("Jan-Jun",lambda z:z[1]<"2026-07"),("Jul-Dec",lambda z:z[1]>="2026-07")):
        Z=[z for z in G[k] if sel(z)]
        if Z:
            s=sum(z[2] for z in Z); r=np.array([z[3] for z in Z]); u=np.array([z[2] for z in Z]); rng=np.random.default_rng(1); bs=[(lambda j:r[j].sum()/u[j].sum())(rng.integers(0,len(r),len(r))) for _ in range(1000)]
            print(f"{k[0]:20s} {k[1]:16s} {lab:8s} {len(Z):5d} bets {s:7.0f}u {r.sum():+7.0f}u ROI {r.sum()/s:+.0%} (90%: {np.quantile(bs,.05):+.0%} to {np.quantile(bs,.95):+.0%}) won {np.mean(r>0):.0%}")
for g in("horse out 3-10%","horse out 10%+"):
    print(g,{s:(len(Z),round(sum(z[2] for z in Z)),round(sum(z[3] for z in Z))) for s in sys.argv[1:] for Z in[[z for m in("drifted","same or shorter") for z in G[(g,m)] if z[0]==s]] if Z})
