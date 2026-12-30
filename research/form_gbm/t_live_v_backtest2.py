"""Part 2: is the backtest's price shorter because it only sees the horses that ran, and is it a better price or just a different one?"""
import sys,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("/home/user/fk-model/research/form_gbm/t_live_v_backtest.py").read())
fin=np.asarray(D["finish"],float); bsp=np.asarray(D["bsp"],float); rows=[]
rn=collections.defaultdict(list); EN={}; NF=[]
for i in np.where((date>=LO)&(date<=HI)&np.isfinite(p))[0]: rn[ri[i]].append(i)
for r,I in rn.items():
    M=sheets.get((date[I[0]],sl(trk[I[0]]))); 
    if not M: continue
    O,V,X=live(*M[0]); lp=[1/V[norm(nm[i])] if norm(nm[i]) in V else np.nan for i in I]
    if not np.all(np.isfinite(lp)): continue
    if M[0][0] not in EN:
        f=LB+M[0][0]+"-entry-numbers.txt"; EN[M[0][0]]={norm(a[2]):(int(a[0]),a[3]=="True",a[4]=="True") for a in (l.strip().split("|") for l in open(f))if len(a)==5 and a[0].isdigit()} if os.path.exists(f) else {}
    E=EN[M[0][0]]; rc={E[norm(nm[i])][0] for i in I if norm(nm[i]) in E}
    if len(rc)!=1: continue
    rc=rc.pop(); fld=[h for h,(c,em,sc) in E.items() if c==rc and not em and not sc and h in V]
    Srun=sum(lp)/max(sum(1/V[h] for h in fld),1e-9); lp=[z/max(sum(1/V[h] for h in fld),1e-9) for z in lp]; NF.append(len([h for h in fld if h not in {norm(nm[i]) for i in I}])); pb=p[I]/np.sum(p[I]); w=fin[I]==1
    if w.sum()!=1: continue
    tb=np.array([recs[i].get("tab_first",np.nan) for i in I]); q=1/bsp[I]; q=q/np.nansum(q)
    rows.append((r,Srun,pb,np.array(lp),w,q,tb,I))
print("races",len(rows),"| horses out after we priced, per race",np.round(np.mean(NF),2),"| races with one or more out",np.round(np.mean(np.array(NF)>0),2)); S_=np.array([x[1] for x in rows]); print("live chance held by the horses that ran: median",np.round(np.median(S_),3),"quartiles",np.round(np.percentile(S_,[10,25,50,75,90]),3))
for lab,m in (("nobody came out (>98%)",S_>.98),("2-10% came out",(S_<=.98)&(S_>.9)),("over 10% came out",S_<=.9)):
    X=[x for x,k in zip(rows,m) if k]
    if X:
        a=np.concatenate([x[2]/x[3] for x in X]); c=np.concatenate([x[2]/(x[3]/x[1]) for x in X]); print(f"{lab:26} races {len(X)} backtest chance / live chance median {np.median(a):.3f} | after re-spreading live {np.median(c):.3f}")
ll=lambda f: -np.mean([np.log(max(f(x)[x[4]][0],1e-9)) for x in rows])
kl=lambda f: np.mean([np.nansum(x[5]*np.log(x[5]/np.maximum(f(x),1e-9))) for x in rows if np.all(np.isfinite(x[5]))])
for lab,f in (("backtest",lambda x:x[2]),("live, re-spread over the runners",lambda x:x[3]/x[1]),("BSP",lambda x:x[5])): print(f"{lab:34} winner log loss {ll(f):.4f} | distance from BSP {kl(f):.4f}")
# the backtest's own bets, if its price were spread as at the open (chance times the share the runners held live)
SR={x[0]:x[1] for x in rows}; lp={}
def rerun(pp,lab):
    f=np.array([r.get("tab_first",np.nan) for r in recs],float); cov=np.bincount(ri,weights=~np.isfinite(f),minlength=D["n_races"])==0; DD=dict(D); DD["open"]=f
    ok=np.isin(ri,list(SR)); x=L.bets(DD,np.where(cov[ri]&ok,pp,np.nan),mult=.95,lo=1.6,hi=30.,cap=6.)
    qq=1/np.where(np.isfinite(pp)&(pp>0),pp,np.nan); ib=np.isfinite(qq)&(qq>=1.6)&(qq<=30); o=np.lexsort((np.where(ib,qq,np.inf),ri)); ps=np.zeros(len(pp),int); ps[o]=np.arange(len(pp))-st[ri[o]]; x=x[(ib&(ps<3))[x[:,0].astype(int)]]
    print(f"{lab:56} {len(x)} bets {x[:,1].sum():.0f}u {x[:,3].sum():+.0f}u ROI {x[:,3].sum()/x[:,1].sum():+.0%}")
rerun(p,"backtest as it is (same races)"); p2=p.copy(); p3=np.full(len(p),np.nan)
for x in rows: p2[x[7]]=x[2]*x[1]; p3[x[7]]=x[3]
rerun(p2,"backtest price, spread over the field as it was priced"); rerun(p3,"live model's price through the backtest's bet rule")
k=[r for (d,h),r in LV.items() if (d,h) in {(date[i],norm(nm[i])) for x in rows for i in x[7]}]; print("live book, same races",len(k),round(sum(r["units"] for r in k)),round(sum(r["pl"] for r in k)))
