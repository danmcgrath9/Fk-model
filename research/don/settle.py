"""Settle the tips on paper from Betwatch pulls in FK_SCRATCH/don/*.md (betwatch_national.py over his race days; never committed). Update LAST before a new settle."""
LAST="2026-12-24"   # race days before this date
import os,json,csv,io,glob,re,difflib,collections
csv.field_size_limit(10**9); S=os.environ["FK_SCRATCH"].rstrip("/")+"/"; n=lambda s:re.sub("[^a-z]","",(s or "").lower())
T=[t for t in json.load(open(S+"dontips.json")) if t["horse"] and t["price"] and t["units"] and t["price"]>1.2 and t["day"]<LAST]
R=collections.defaultdict(list); got=set()
for f in glob.glob(S+"don/*.md")+[S+"bw-settle-1223.md"]:
    t=open(f,errors="ignore").read(); a=t.find("CSV-BEGIN"); b=t.find("CSV-END")
    if a<0 or b<0: continue
    for r in csv.DictReader(io.StringIO(t[a+9:b].strip())):
        k=(r["date"],r["track"],r["race"],r["number"])
        if k not in got and r["date"]<LAST: got.add(k); R[r["date"]].append(r)
import datetime as dt
seen=set(); tot=st=0; W=[]; miss=[]; bsp_b=bsp_n=0; rat=[]
for t in T:
    best=None
    for o in (0,1,-1):
        d=str(dt.date.fromisoformat(t["day"])+dt.timedelta(days=o))
        for r in R.get(d,[]):
            q=difflib.SequenceMatcher(None,n(r["name"]),n(t["horse"])).ratio()+(0.15 if t["race"] and int(r["race"])==t["race"] else 0)+(0.15 if n(t["track"])[:5] in n(r["track"]) or n(r["track"])[:5] in n(t["track"]) else 0)-(0.05*abs(o))
            if best is None or q>best[0]: best=(q,d,r)
    if not best or best[0]<0.9: miss.append((t["day"],t["track"],t["race"],t["horse"],best and round(best[0],2),best and best[2]["name"])); continue
    q,d,r=best; k=(d,r["track"],r["race"],r["number"])
    if k in seen: continue
    seen.add(k); u=t["units"]; ew="EACH" in t["kind"]
    f=[x for x in R[d] if x["track"]==r["track"] and x["race"]==r["race"] and not x["scr_min"]]
    pos=int(float(r["pos"])) if r["pos"] not in("",None) else None
    if r["scr_min"] or (not r["bsp"] and pos in(None,0)): W.append((d,r["track"],r["race"],r["name"],t["price"],u,t["kind"],"VOID",0,0,r["bsp"])); continue
    places=3 if len(f)>=8 else 2 if len(f)>=5 else 1
    s=u*(2 if ew else 1); pl=(u*(t["price"]-1) if pos==1 else -u)
    if ew: pp=(t["place"] or [1+(t["price"]-1)/4])[0]; pl+=u*(pp-1) if pos and pos<=places else -u
    tot+=pl; st+=s; b=float(r["bsp"]) if r["bsp"] else None
    if b: rat.append((t["price"]/b,s)); bsp_n+=1; bsp_b+=t["price"]>b
    W.append((d,r["track"],r["race"],r["name"],t["price"],u,t["kind"],pos,s,round(pl,2),b))
for w in W: print(*w)
print("unmatched",miss)
L=[w for w in W if w[7]!="VOID"]
print(f"bets {len(L)} won {sum(w[7]==1 for w in L)} staked {st:.1f}u P/L {tot:+.2f}u ${tot*50:+.0f} ROI {100*tot/st:.1f}% beat BSP {bsp_b}/{bsp_n} weighted price/BSP {sum(a*b for a,b in rat)/sum(b for a,b in rat):.3f}")
lv=sum((w[4]-1) if w[7]==1 else -1 for w in L); print("level stakes win only",round(lv,2)); 
bs=sum((w[8] if 'EACH' not in w[6] else w[5])*((w[10]-1)*0.94 if w[7]==1 else -1) for w in L if w[10]); print("same bets at BSP after 6% comm, win part",round(bs,2))
wk=collections.Counter()
for w in L: wk[dt.date.fromisoformat(w[0]).isocalendar()[1]]+=w[9]
print({k:round(v,1) for k,v in sorted(wk.items())}); print("biggest",sorted(L,key=lambda w:-w[9])[:3])
print("pos values",collections.Counter(r["pos"] for v in R.values() for r in v).most_common(8))
