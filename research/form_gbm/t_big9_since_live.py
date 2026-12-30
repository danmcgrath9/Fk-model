"""Since live (9 Oct Victoria, 23 Dec other states): the actual live opening bets, then the same horses at each other big
bookmaker's own first price if that price was still inside the order sheet's own steps. Local only; totals out."""
import sys,re,csv,io,pickle,collections,glob,os
sys.path.insert(0,"/home/user/fk-model/research/form_gbm"); sys.path.insert(0,"/home/user/fk-model/research/form_gbm/pipeline")
import numpy as np, running_record as rr, states_opens as so, bench as b
from pathlib import Path
csv.field_size_limit(10**9); S="/tmp/claude-0/s/108683065754/scratchpad/"; DATA="/home/user/fk-model/data/"
BIG=["sportsbet","betdeluxe","pointsbet","neds","ladbrokes","unibet","betr","palmerbet"]
nm=lambda s: re.sub(r"[^a-z0-9]","",re.sub(r"\s*\(\d+e\)\s*$","",s).lower())
B=pickle.load(open(S+"bwnat/books.pkl","rb")); px={}
for (d,s,tr,rc,h),v in B.items():
    if d>="2026-10-09": px[(d,int(float(rc)),h)]=v if (d,int(float(rc)),h) not in px else px[(d,int(float(rc)),h)]
del B
BW={}
for d in ("1223","1224","1226","1227","1228","1229","1230"):
    t=open(S+f"bw-settle-{d}.md").read(); a=t.find("CSV-BEGIN")+9
    for r in csv.DictReader(io.StringIO(t[a:t.find("CSV-END")].strip())):
        v={}
        for k in ["tab"]+BIG:
            c=r.get(k+"_first") or ""
            if c: v[k+"_first"]=float(c.split(":")[0])
        for e in (r["xf"] or "").split(";"):
            q=e.split(":")
            if len(q)>1 and q[0] in BIG: v[q[0]+"_first"]=float(q[1])
        BW[(r["date"],r["track"],int(r["race"]),nm(r["name"]))]=(v,r)
        px[(r["date"],int(r["race"]),nm(r["name"]))]=v
def steps(path):
    o=collections.defaultdict(list)
    for x in csv.DictReader(open(path)): o[(int(x["race"]),nm(x["horse"]))].append((float(x["min_odds"]),float(x["max_odds"]) if x.get("max_odds") else 1e9,float(x["stake_units"])))
    return o
units=lambda st,p: sum(u for lo,hi,u in st if lo<=p<=hi)
R=[]   # (group, date, race, horse, tab units, tab pl, won, ded, steps)
for r in rr.open_book():
    if r["result"]=="void": continue
    P=f"{r['date']}-{r['meeting']}"; st=steps(rr.sheet_for(P))[(r["race"],nm(r["horse"]))]
    R.append(("VIC",r["date"],r["race"],nm(r["horse"]),r["units"],r["pl"],r["result"]=="WON",r["ded"],st))
print("VIC from 2 Nov",len(R),round(sum(x[4] for x in R),2),round(sum(x[5] for x in R),2))
# October (9 Oct to 1 Nov): sheets of record at TAB's first price, finishes from the Form King history
D=b.load(S+"own/out/_ds_oof_VIC.npz"); ri=D["race_idx"]; dt=np.asarray(D["date"]).astype(str)[ri]; fin=np.asarray(D["finish"],float); k=(dt>="2026-10-09")&(dt<"2026-11-02")
F={(d,nm(n)):f for d,n,f in zip(dt[k],np.asarray(D["name"]).astype(str)[k],fin[k])}; del D
o0=len(R)
for f in sorted(glob.glob(DATA+"live_bets/2026-10-*-betmatic-preopen.csv")+glob.glob(DATA+"live_bets/2026-11-01-*-betmatic-preopen.csv")):
    d=os.path.basename(f)[:10]
    if d<"2026-10-09" or "ballarat" in f and d=="2026-10-23" or "traralgon" in f: continue
    ded=rr.reported_deductions(os.path.basename(f)[:-len("-betmatic-preopen.csv")])
    for (rc,h),st in steps(f).items():
        p=px.get((d,rc,h),{}).get("tab_first"); fi=F.get((d,h))
        if not p or fi is None or not np.isfinite(fi) or fi==0: continue
        u=units(st,p)
        if u: dd=ded.get(rc,0.); R.append(("OCT",d,rc,h,u,u*(p-1)*(1-dd) if fi==1 else -u,fi==1,dd,st))
O=R[o0:]; print("Oct rebuilt",len(O),sum(x[6] for x in O),round(sum(x[4] for x in O),2),round(sum(x[5] for x in O),2),"| book: 112, 25 won, 238.83u, +217.67u")
o1=len(R); KNOWN={("2026-12-28","mandycanrun"):.13,("2026-12-29","silverserenade"):.06}   # TAB deduction BetMatic confirmed
TR={"orange":"Orange","townsville":"Townsville","geraldton":"Geraldton","beaumont":"Newcastle","lismore":"Lismore","naracoorte":"Naracoorte","sapphire-coast":"Sapphire Coast","bunbury":"Bunbury","ascot":"Ascot","canterbury":"Canterbury","hobart":"Hobart","ipswich":"Ipswich","wagga":"Wagga","beaudesert":"Beaudesert","randwick":"Randwick","eagle-farm":"Eagle Farm","toowoomba":"Toowoomba","warwick":"Warwick","morphettville-parks":"Morphettville","corowa":"Corowa","gosford":"Gosford","bowraville":"Bowraville","coffs-harbour":"Coffs Harbour","pinjarra":"Pinjarra"}
ST={}   # (date, race, horse) -> state, for the by-state table
for f in sorted(glob.glob(DATA+"state_bets/2026-12-[23][0-9]-*-betmatic-preopen.csv")):
    P=os.path.basename(f)[:-len("-betmatic-preopen.csv")]; d=P[:10]; v=P[11:]
    if v not in TR: continue
    bets,_,_=so.fills(Path(DATA+"state_bets"),P); st0=steps(f)
    for x in bets:
        e=BW.get((d,TR[v],int(x["race"]),nm(x["horse"])))
        if not e: print("missing",P,x["horse"]); continue
        r=e[1]
        if P=="2026-12-26-beaumont": r=BW[("2026-12-27","Newcastle",int(x["race"]),nm(x["horse"]))][1]   # put back a day: bet at the 26 Dec open, run on the 27th
        if not r["bsp"] and r["pos"] in ("","0"): continue
        ST[(d,int(x["race"]),nm(x["horse"]))]=r["state"]; u=float(x["units"]); w=r["pos"]=="1"; dd=KNOWN.get((d,nm(x["horse"])),0.); R.append(("OTHER",d,int(x["race"]),nm(x["horse"]),u,u*(float(x["open"])*(1-dd)-1) if w else -u,w,0.,st0[(int(x["race"]),nm(x["horse"]))]))
O=R[o1:]; print("Other states",len(O),sum(x[6] for x in O),round(sum(x[4] for x in O),2),round(sum(x[5] for x in O),2),"| record: 58, 16 won, 134.75u, +172.52u")
def tab(sel,lab,lo="",hi="9"):
    print("\n"+lab); X=[x for x in R if x[0] in sel and lo<=x[1]<=hi]; T=[0,0,0.,0.]
    print(f"tab {len(X)} bets {sum(x[6] for x in X)} won {sum(x[4] for x in X):.1f}u {sum(x[5] for x in X):+.1f}u")
    for bk in BIG:
        n=w=0; s=p=0.; pr=0
        for g,d,rc,h,u,pl,won,dd,st in X:
            q=px.get((d,rc,h),{}).get(bk+"_first")
            if not q: continue
            pr+=1; y=units(st,q)
            if y: n+=1; w+=won; s+=y; p+=y*(q-1)*(1-dd) if won else -y
        print(f"{bk} priced {pr} | {n} bets {w} won {s:.1f}u {p:+.1f}u ROI {p/max(s,1e-9):+.0%} ${p*50:+,.0f}")
tab(("VIC",),"VIC since 2 Nov"); tab(("OCT",),"VIC 9 Oct-1 Nov"); tab(("OTHER",),"other states since 23 Dec"); tab(("VIC","OCT","OTHER"),"ALL SINCE LIVE")
A=("VIC","OCT","OTHER")
tab(A,"LAST MONTH (28 Nov on)","2026-11-28")
for lab,lo,hi in (("9-31 Oct","2026-10-09","2026-10-31"),("Nov","2026-11-01","2026-11-30"),("Dec","2026-12-01","2026-12-31")): tab(A,lab,lo,hi)

# by state (founder, 31 Dec 2026: "what's the go with the other bookies for all states")
R0=R
for stt in ("NSW","QLD","WA","SA","TAS"):
    R=[x for x in R0 if x[0]=="OTHER" and ST.get((x[1],x[2],x[3]))==stt]; tab(("OTHER",),"STATE "+stt)
R=R0
