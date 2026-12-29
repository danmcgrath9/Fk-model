"""The extra bets a lower minimum lets in, against Betfair SP (founder, 29 Dec 2026: "What about versus bsp")."""
import json,sys,numpy as np
sys.path.insert(0,"/tmp/claude-0/s/108683065754/scratchpad/shortmin"); from an import stk,total,pl,DED
R=json.load(open("/tmp/claude-0/s/108683065754/scratchpad/shortmin/runners_bsp.json")); rows=[]
for st,d,p,t,mo,w,o1,f,bsp,q in R:
    m=mo*(1.15/1.2)**(1/.78); rows.append((st,d,p,t,m if m<4 else mo,w,bsp,q))
BD=((0,3),(3,4),(4,5),(5,6),(6,7.5),(7.5,10),(10,15),(15,60))
def line(n,L): # L: stake, open, won, bsp, q
    if not L: return
    s=np.array([x[0] for x in L]); t=np.array([x[1] for x in L]); w=np.array([x[2] for x in L]); b=np.array([x[3] for x in L]); q=np.array([x[4] for x in L])
    beat=np.average(t/b-1,weights=s); ev=s*(q*(t-1)*(1-DED)-(1-q)); evn=s*(q*(t-1)-(1-q)); tab=np.where(w,s*(t-1)*(1-DED),-s); bp=np.where(w,s*(b-1)*.93,-s)
    print(f"| {n} | {len(L)} | {(t>b).mean():.0%} | {np.median(t/b)-1:+.0%} | {w.mean():.1%} / {q.mean():.1%} | {tab.sum():+.0f}u ({tab.sum()/s.sum():+.0%}) | {bp.sum():+.0f}u ({bp.sum()/s.sum():+.0%}) | {evn.sum()/s.sum():+.1%} | {ev.sum()/s.sum():+.1%} |")
H="| | bets | opened over BSP | median open v BSP | won / BSP said | at TAB open | same bets at BSP | value by BSP, no deductions | value by BSP, after 16% |\n|---|---|---|---|---|---|---|---|---|"
def add(a,b,g,lo="0",hi="9"): return [(stk(p,m*(1-g)),t,w,bs,q) for st,d,p,t,m,w,bs,q in rows if a<=m<b and m*(1-g)<=t<m and stk(p,m*(1-g))>0 and lo<=d<hi and bs>1 and q>0]
def now(a,b,lo="0",hi="9"): return [(total(p,t,m),t,w,bs,q) for st,d,p,t,m,w,bs,q in rows if a<=m<b and t>=m and lo<=d<hi and bs>1 and q>0 and total(p,t,m)>0]
nm=lambda a,b: f"${a:g} to ${b:g}" if a else f"under ${b:g}"
print("EXTRA BETS, 5% lower minimum\n"+H)
for a,b in BD: line(nm(a,b),add(a,b,.05))
print("\n$3 to $4 by half and by how far under\n"+H)
line("Jan-Jun",add(3,4,.05,"0","2026-07")); line("Jul-Dec",add(3,4,.05,"2026-07","9"))
for g in (.02,.05,.10): line(f"{g:.0%} lower",add(3,4,g))
print("\nTHE BETS WE MAKE NOW\n"+H)
for a,b in BD: line(nm(a,b),now(a,b))
line("all",now(0,99))
