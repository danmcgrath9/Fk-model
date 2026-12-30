"""The backtest with the field TAB had at the open (31 Dec 2026). The out-of-fold chances are spread over the horses that RAN, but a
first price is quoted with every later scratching still in, so a race that loses horses looks like value it never was.
Here each runner's chance is multiplied by the share of the bookmaker's own opening market the final runners held, and a
winner pays 1 - (the share that came out) instead of the flat average deduction. Run in scratch own/. Totals only."""
import csv,io,sys,collections,numpy as np,pickle
sys.path.insert(0,"/home/user/fk-model/research/form_gbm")
import statelab as L, bench as b, books_check14 as bc
norm=bc.norm; BIG=["tab","sportsbet","neds","ladbrokes","pointsbet","unibet","betr","palmerbet"]
RC=collections.defaultdict(list); WH={}
for k,v in bc.BK.items():
    if k[0]>="2026-01-01": RC[k[:4]].append((k[4],v)); WH[(k[0],k[4])]=k[:4]
out={}; ROW=[]; CUT={}
for q in ("q1","q2","q3","q4"):   # TAB's price 10, 20, 30, 60 seconds after its first (only runners cut 3%+ inside ten minutes are listed)
    t=open(f"../early/{q}.md").read(); a=t.find("CSV-BEGIN")+9
    for r in csv.DictReader(io.StringIO(t[a:t.find("CSV-END")].strip())): CUT[(r["date"],r["state"],norm(r["name"]))]=r
for st in sys.argv[1:]:
    ds,pf=("out/_ds_oof_VIC.npz","ch/VIC/p_oof_blend9.npy") if st=="VIC" else ((f"out/_ds_tune_{st}.npz",f"ch/{st}-tune/p_own.npy") if st in("NSW","WA","TAS","SA","NT") else (f"out/_ds_pool_{st}.npz",f"ch/{st}-pool/p_own.npy"))
    D=b.load(ds); p=np.load(pf).astype(float); ri=D["race_idx"]; nR=D["n_races"]; date=np.asarray(D["date"]).astype(str)[ri]; p=np.where(date>="2026-01-01",p,np.nan); N=[norm(x) for x in np.asarray(D["name"]).astype(str)]
    recs=[bc.idx.get((d,n),{}) if d>="2026-01-01" else {} for d,n in zip(date,N)]; hi=30. if st in("VIC","NSW") else 15.; ed=1.05 if st in("QLD","WA") else .95
    byr=collections.defaultdict(list); [byr[r].append(i) for i,r in enumerate(ri) if date[i]>="2026-01-01"]
    def share(k):
        """Emergencies are quoted but are not in the book (TAB's book is 1.32 with or without them, 23-30 Dec 2026) and this
        data does not flag them. So the share is the runners' book over the bookmaker's normal full book (its median in races
        where nobody but the runners was quoted), never under runners / everyone quoted and never over 1."""
        f=np.ones(len(p)); no=np.zeros(len(p)); T=[]; base=[]
        for r,I in byr.items():
            key=collections.Counter(WH.get((date[i],N[i])) for i in I).most_common(1)[0][0]
            if key is None: continue
            ran={N[i] for i in I}; A=[(n,v) for n,v in RC[key] if v.get(k+"_first",0)>1 and v.get(k+"_min") is not None]
            t0=sorted(v[k+"_min"] for n,v in A if n in ran)
            if len(t0)<len(I): continue
            t0=t0[len(t0)//2]; al=[(n,1/v[k+"_first"]) for n,v in A if n in ran or v[k+"_min"]<=t0+10]
            R_=sum(x for n,x in al if n in ran); Q=sum(x for n,x in al); T.append((I,R_,Q,len(al)-len(ran)))
            if len(al)==len(ran): base.append(R_)
        bk=np.median(base) if base else 1.3
        for I,R_,Q,n in T:
            if n: f[I]=max(R_/Q,min(1.,R_/bk)); no[I]=n
        if k=="tab": print(st,"normal full book",round(float(bk),3),"races",len(T))
        return f,no
    def run(k,pp,dd,fill=None,mu=1.):
        f=np.array([r.get(k+"_first",np.nan) for r in recs],float); cov=np.bincount(ri,weights=~np.isfinite(f),minlength=nR)==0; DD=dict(D); DD["open"]=f
        B=L.bets(DD,np.where(cov[ri],pp,np.nan),mult=ed*mu,lo=1.6,hi=hi,cap=6.)
        if not len(B): return B
        if fill is None:
            q=1/np.where(np.isfinite(pp)&(pp>0),pp,np.nan); ib=np.isfinite(q)&(q>=1.6)&(q<=hi); o=np.lexsort((np.where(ib,q,np.inf),ri)); s0=np.r_[0,np.cumsum(np.bincount(ri,minlength=nR))[:-1]]; ps=np.zeros(len(p),int); ps[o]=np.arange(len(p))-s0[ri[o]]; B=B[(ib&(ps<3))[B[:,0].astype(int)]]
        else: B=B[np.isin(B[:,0].astype(int),fill)]
        if dd is not None and len(B): i=B[:,0].astype(int); B=B.copy(); w=B[:,3]>0; B[w,3]=B[w,1]*(B[w,2]-1)*(1-dd[i[w]])
        return B
    f=share("tab")[0]; bs=np.asarray(D["bsp"],float); keep=[r.get("tab_first") for r in recs]; C=[CUT.get((d,st,n)) for d,n in zip(date,N)]; pf_=p*f; BAR=1.
    for dl in ("first","s10","s20","s30","s60"):
        for r,c,t in zip(recs,C,keep):
            if t is not None: r["tab_first"]=min(t,float(c[dl])) if c and dl!="first" and c[dl] else t
        for mu in (1.,.98,.95,.93,.90):
            B=run("tab",pf_,1-f,None,mu)
            for x in B: j=int(x[0]); ROW.append((st,mu,dl,j,date[j],x[1],x[2],x[3],x[1]*((1+(x[2]-1)*f[j])/bs[j]-1)))
    print(st,"ok",flush=True)
pickle.dump(ROW,open("delay_"+"_".join(sys.argv[1:])+".pkl","wb"))
