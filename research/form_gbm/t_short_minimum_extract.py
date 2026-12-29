"""Top-3 rated runners in 2026 with TAB's first price, our minimum and the result, one small file (founder, 29 Dec 2026)."""
import sys,os,re,pickle,json,collections,gc
os.chdir("/tmp/claude-0/s/108683065754/scratchpad/own"); sys.path.insert(0,"/home/user/fk-model/research/form_gbm")
import numpy as np, statelab as L, bench as b
norm=lambda s: re.sub(r"[^a-z0-9]","",re.sub(r"\s*\(\d+e\)\s*$","",s).lower())
B=pickle.load(open("../bwnat/books.pkl","rb")); V=collections.defaultdict(dict)
for (d,s,tr,rc,nm),v in B.items():
    if d>="2026-01": V[s][(d,nm)]=v.get("tab_first",np.nan)
del B; gc.collect(); out=[]
for st in ("NT","TAS","SA","WA","QLD","VIC","NSW"):
    TN=st in("NSW","WA","TAS","SA","NT")
    ds,pf=(("out/_ds_oof_VIC.npz","ch/VIC/p_oof_blend9.npy") if st=="VIC" else ((f"out/_ds_tune_{st}.npz",f"ch/{st}-tune/p_own.npy") if TN else (f"out/_ds_pool_{st}.npz",f"ch/{st}-pool/p_own.npy")))
    Z=np.load(ds,allow_pickle=True); D={k:Z[k] for k in ("race_idx","date","name","finish","bsp","q","track","jockey") if k in Z.files}
    nR=len(D["date"]); p=np.load(pf).astype(float); ri=D["race_idx"]; m=np.asarray(D["date"]).astype(str)[ri]
    t=np.array([V[st].get((d,norm(x)),np.nan) for d,x in zip(m,np.asarray(D["name"]).astype(str))],float)
    q=np.asarray(D["bsp"],float); iv=np.where(np.isfinite(q)&(q>1),1/q,0); Q=iv/np.maximum(np.bincount(ri,weights=iv,minlength=nR)[ri],1e-9)
    full=lambda x:(np.bincount(ri,weights=~(np.isfinite(x)&(m>="2026")),minlength=nR)==0)[ri]
    ok=full(np.where(t>1,t,np.nan))&full(p)&np.isfinite(q); qq=1/np.where(ok,p,np.nan); hi=30. if st in("VIC","NSW") else 15.; ml=1.05 if st in("QLD","WA") else .95
    inb=ok&(qq>=1.6)&(qq<=hi); key=np.where(inb,qq,np.inf); o2=np.lexsort((key,ri)); pos=np.zeros(len(p),int); start=np.r_[0,np.cumsum(np.bincount(ri,minlength=nR))[:-1]]; pos[o2]=np.arange(len(p))-start[ri[o2]]; top=inb&(pos<3)
    field=np.bincount(ri,minlength=nR)[ri]; meet=np.char.add(np.asarray(D["track"]).astype(str)[ri],np.char.add("|",m)); jk=np.asarray(D["jockey"]).astype(str); cnt=collections.Counter(zip(meet,jk))
    mo=ml*(1.2/p**.82)**(1/.78); fin=np.asarray(D["finish"],float)
    for i in np.where(top&(t>=.80*mo)&(t<6*qq))[0]:
        out.append((st,m[i],float(p[i]),float(t[i]),float(mo[i]),int(fin[i]==1),bool(cnt[(meet[i],jk[i])]==1),int(field[i]),float(q[i]),float(Q[i])))
    print(st,"races",len(np.unique(ri[ok])),"kept",len(out),flush=True); del Z,D; gc.collect()
json.dump(out,open("../shortmin/runners_bsp.json","w"))
