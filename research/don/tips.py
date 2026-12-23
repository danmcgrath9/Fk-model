"""Every tip the Don has posted, once each, with its race day (writes FK_SCRATCH/dontips.json). Run before settle.py."""
import json,re,subprocess,sys,datetime as dt
from zoneinfo import ZoneInfo
sys.argv=["x","AnthonyDon_","--reparse"]
src=open("/home/user/fk-model/scripts/x_watch.py").read().split("if a.image:")[0]
import os; os.chdir("/home/user/fk-model"); exec(src)
D=["MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY","SUNDAY"]
out=[]
for l in open(LOG):
    d=json.loads(l); t0=dt.datetime.fromisoformat(d["at"].replace("Z","+00:00")).astimezone(ZoneInfo("Australia/Melbourne")).date()
    L=[(t,False) for t in parse([x for x in d["text"].split("\n") if x.strip()])]
    for o in d.get("ocr") or []:
        L+=[(t,True) for t in parse(o)]; 
    for t,card in L:
        w=t.get("when") or ""; head=next((x for x in D if x in w),None)
        day=t0
        if head: day=t0+dt.timedelta(days=(D.index(head)-t0.weekday())%7)
        elif "TOMORROW" in w: day=t0+dt.timedelta(days=1)
        out.append(dict(day=str(day),when=w,card=card,post=str(t0),track=t["track"],race=t["race"],horse=t["horse"],price=t["price"],place=t.get("place"),prices=t["prices"],units=t["units"],kind=t["kind"],flags=t["flags"]))
seen=[]
for o in out:
    k=re.sub("[^a-z]","",(o["horse"] or "").lower())+"|"+re.sub("[^a-z]","",o["track"].lower())
    m=next((x for q,x in seen if q==k and abs((dt.date.fromisoformat(x["day"])-dt.date.fromisoformat(o["day"])).days)<=4),None)
    if m is None: seen.append((k,o))
    elif m["card"] and not o["card"]: m.update(o)
T=sorted([x for _,x in seen],key=lambda x:x["day"]); json.dump(T,open(S0:=os.environ["FK_SCRATCH"]+"/dontips.json","w"),indent=0)
for t in T: print(t["day"],t["track"],t["race"],t["horse"],t["price"],t["place"],t["units"],t["kind"],"card" if t["card"] else "",t["flags"] or "")
print(len(T))
