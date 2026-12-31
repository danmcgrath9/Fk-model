"""Founder, 31 Dec 2026: "If you don't back apprentices in SA, does our ROI and units get better".
Opening bets at TAB's first price, 2026, top 3 rated a race, current minimums, chances on the field TAB had at the open
(same method as t_open_field.py). Split by the rider on the day being an apprentice. Every state, so SA has a control.
Run in scratch own/ with the states as arguments. Totals only."""
import sys,collections,numpy as np
sys.path.insert(0,"/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b, books_check14 as bc
norm=bc.norm; RC=collections.defaultdict(list); WH={}
for k,v in bc.BK.items():
    if k[0]>="2026-01-01": RC[k[:4]].append((k[4],v)); WH[(k[0],k[4])]=k[:4]
rng=np.random.default_rng(1)
def line(lab,B,bsp):
    if not len(B): print(f"  {lab:34s} none"); return
    u,r,i=B[:,1],B[:,3],B[:,0].astype(int); j=rng.integers(0,len(B),(2000,len(B))); bs=r[j].sum(1)/u[j].sum(1); q=bsp[i]; ok=np.isfinite(q)&(q>1); w=r>0
    print(f"  {lab:34s} {len(B):4d} bets {u.sum():6.0f}u {r.sum():+6.0f}u ROI {r.sum()/u.sum():+5.0%} (90% {np.quantile(bs,.05):+.0%} to {np.quantile(bs,.95):+.0%}) won {w.sum()} v {np.nansum(1/q[ok]):.0f} BSP said; at BSP {(u[ok]*np.where(w[ok],(q[ok]-1)*.95,-1)).sum()/u[ok].sum():+.0%}")
for st in sys.argv[1:]:
    ds,pf=("out/_ds_oof_VIC.npz","ch/VIC/p_oof_blend9.npy") if st=="VIC" else ((f"out/_ds_tune_{st}.npz",f"ch/{st}-tune/p_own.npy") if st in("NSW","WA","TAS","SA","NT") else (f"out/_ds_pool_{st}.npz",f"ch/{st}-pool/p_own.npy"))
    D=b.load(ds); p=np.load(pf).astype(float); ri=D["race_idx"]; nR=D["n_races"]; date=np.asarray(D["date"]).astype(str)[ri]; p=np.where(date>="2026-01-01",p,np.nan); N=[norm(x) for x in np.asarray(D["name"]).astype(str)]
    Z=np.load(ds,allow_pickle=True); c=[str(x) for x in Z["cols"]]
    ap=Z["X"][:,c.index("apprenticeJockey")]==1; cl=Z["X"][:,c.index("raw_apprentice_claim")]; bsp=np.asarray(D["bsp"],float)
    recs=[bc.idx.get((d,n),{}) if d>="2026-01-01" else {} for d,n in zip(date,N)]; hi=30. if st in("VIC","NSW") else 15.; ed=.9975 if st in("QLD","WA") else .9025
    byr=collections.defaultdict(list); [byr[r].append(i) for i,r in enumerate(ri) if date[i]>="2026-01-01"]
    f=np.ones(len(p)); T=[]; base=[]
    for r,I in byr.items():
        key=collections.Counter(WH.get((date[i],N[i])) for i in I).most_common(1)[0][0]
        if key is None: continue
        ran={N[i] for i in I}; A=[(n,v) for n,v in RC[key] if v.get("tab_first",0)>1 and v.get("tab_min") is not None]
        t0=sorted(v["tab_min"] for n,v in A if n in ran)
        if len(t0)<len(I): continue
        t0=t0[len(t0)//2]; al=[(n,1/v["tab_first"]) for n,v in A if n in ran or v["tab_min"]<=t0+10]
        R_=sum(x for n,x in al if n in ran); Q=sum(x for n,x in al); T.append((I,R_,Q,len(al)-len(ran)))
        if len(al)==len(ran): base.append(R_)
    bk=np.median(base) if base else 1.3
    for I,R_,Q,n in T:
        if n: f[I]=max(R_/Q,min(1.,R_/bk))
    o=np.array([r.get("tab_first",np.nan) for r in recs],float); cov=np.bincount(ri,weights=~np.isfinite(o),minlength=nR)==0; DD=dict(D); DD["open"]=o; pp=np.where(cov[ri],p*f,np.nan)
    B=L.bets(DD,pp,mult=ed,lo=1.6,hi=hi,cap=6.); q=1/np.where(np.isfinite(pp)&(pp>0),pp,np.nan); ib=np.isfinite(q)&(q>=1.6)&(q<=hi)
    od=np.lexsort((np.where(ib,q,np.inf),ri)); s0=np.r_[0,np.cumsum(np.bincount(ri,minlength=nR))[:-1]]; ps=np.zeros(len(p),int); ps[od]=np.arange(len(p))-s0[ri[od]]
    B=B[(ib&(ps<3))[B[:,0].astype(int)]].copy(); w=B[:,3]>0; B[w,3]=B[w,1]*(B[w,2]-1)*f[B[w,0].astype(int)]
    i=B[:,0].astype(int); a=ap[i]; H=date[i]<"2026-07"
    print(f"{st}: apprentices ride {ap[np.isfinite(p)].mean():.0%} of runners, {a.mean():.0%} of our bets")
    line("everything",B,bsp); line("no apprentices",B[~a],bsp); line("apprentices only",B[a],bsp)
    for lab,h in(("Jan-Jun",H),("Jul-Dec",~H)): line(lab+" no apprentices",B[h&~a],bsp); line(lab+" apprentices only",B[h&a],bsp)
    if st in("SA",):
        for k in(0,1.5,2,3,4): line(f"apprentice, claims {k}kg",B[a&(cl[i]==k)],bsp)
        m=date[i].astype("U7"); print("  by month (no app / app units):"," ".join(f"{x[5:]} {B[(m==x)&~a,3].sum():+.0f}/{B[(m==x)&a,3].sum():+.0f}" for x in np.unique(m)))
