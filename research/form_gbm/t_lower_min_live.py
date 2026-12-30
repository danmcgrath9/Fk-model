"""Our actual order sheets with every minimum x0.95 (etc): what the live book would have done. Victoria since 9 Oct, other states since 23 Dec 2026."""
import sys,os,re,csv,glob,collections
sys.path.insert(0,"/home/user/fk-model/research/form_gbm"); import running_record as rr
BASE="/home/user/fk-model/data/"; OUT=collections.defaultdict(lambda:[0,0,0.,0.]); EX=[]
st_of={r["prefix"]:r["state"] for r in csv.DictReader(open(BASE+"state_bets/meetings.csv"))}
for fo in ("live_bets","state_bets"):
    rr.L=BASE+fo
    for res in sorted(glob.glob(f"{rr.L}/2026-*-results.txt")):
        P=os.path.basename(res)[:-12]; sh=f"{rr.L}/{P}-betmatic-preopen.csv" if fo=="state_bets" else rr.sheet_for(P); px={}
        if P[:10]<("2026-12-23" if fo=="state_bets" else "2026-10-09") or not os.path.exists(sh) or not os.path.exists(f"{rr.L}/{P}-prices.txt"): continue
        for l in open(f"{rr.L}/{P}-prices.txt"):
            pa=[x.strip() for x in l.split("#")[0].split(",")]
            if len(pa)>=3 and pa[0].isdigit():
                sc=pa[2].upper().startswith("SCR"); fk,tab=(None,None) if sc else rr.parse_opens(", ".join(pa[3:])); px[(int(pa[0]),rr.norm(pa[1]))]=None if sc else (tab or fk)
        fin=rr.finishes(res); ded=rr.reported_deductions(P); st="VIC" if fo=="live_bets" else st_of.get(P,"?")
        for mu in (1.,.98,.95,.93,.90):
            u=collections.Counter()
            for o in csv.DictReader(open(sh)):
                k=(int(o["race"]),rr.norm(o["horse"])); q=px.get(k)
                if k[0] in rr.OPENED_BEFORE_SHEET.get(P,()): continue
                if q and q>=round(float(o["min_odds"])*mu,2) and (not o.get("max_odds") or q<=float(o["max_odds"])): u[k]+=float(o["stake_units"])
            for k,s in u.items():
                f=fin.get(k)
                if f in (None,"None","0"): continue
                pl=s*(px[k]-1)*(1-ded.get(k[0],0.)) if f=="1" else -s
                for g in (st,"ALL","VIC" if st=="VIC" else "OTHER STATES"):
                    if g=="VIC" and st=="VIC" and g==st and OUT is None: pass
                    c=OUT[(mu,g+("" if g!="VIC" else ""))]; c[0]+=1; c[1]+=f=="1"; c[2]+=s; c[3]+=pl
for g in ("VIC","OTHER STATES","NSW","QLD","WA","SA","TAS","ALL"):
    h=2 if g=="VIC" else 1
    print(g," | ".join(f"x{mu}: {OUT[(mu,g)][0]//h} bets {OUT[(mu,g)][1]//h} won {OUT[(mu,g)][2]/h:.1f}u {OUT[(mu,g)][3]/h:+.1f}u" for mu in (1.,.98,.95,.93,.90) if OUT[(mu,g)][0]))
