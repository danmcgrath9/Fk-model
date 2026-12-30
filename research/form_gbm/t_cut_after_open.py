"""Horses that OPEN over our minimum and are cut under it before the bet lands (founder, 30 Dec 2026, after Maryvale: $3.20,
then $2.40 against $2.55). Is a lower minimum worth having for those? Top 3 rated, 2026, every state, live minimum, 16%
allowance off winnings. Needs scratch files shortmin/runners_name.json (t_short_minimum_extract.py plus the name) and
early/q*.md (scripts/betwatch_early.py); neither is committed."""
import csv,glob,json,re,sys,numpy as np
sys.path.insert(0,"/home/user/fk-model/research/form_gbm"); import stake_rule
S="/tmp/claude-0/s/108683065754/scratchpad/"; DED=.16
norm=lambda s: re.sub(r"[^a-z0-9]","",re.sub(r"\s*\(\d+e\)\s*$","",s.lower()))
C={}
for f in sorted(glob.glob(S+"early/q?.md")):
    for l in open(f):
        if l.startswith("2026-"):
            p=l.strip().split(","); C[(p[0],norm(p[2]))]=[float(x) for x in p[3:]]        # first, s10, s20, s30, s60, s120, s600
last=max(d for d,_ in C); R=[]
for st,d,p,t,mo,w,o1,f,q,Q,nm in json.load(open(S+"shortmin/runners_name.json")):
    if d>last: continue
    m5=mo*(1.15/1.2)**(1/.78); m=m5 if m5<4 else mo; c=C.get((d,nm))
    if c and abs(c[0]-t)>.06*t: c=None                                                    # another horse or another first price
    R.append((st,d,p,t,m,w,Q,c))
stk=lambda p,x: stake_rule.stake(p**.82*x**-.22,x)
def show(lab,L):                                                                           # L: (p, price taken, won, Q)
    n=len(L)
    if not n: print(f"| {lab} | 0 | | | | | |"); return
    s=np.array([max(stk(p,x),.01) for p,x,w,Q in L]); g=np.array([(x-1)*(1-DED) if w else -1. for p,x,w,Q in L]); v=np.array([Q*(1+(x-1)*(1-DED))-1 for p,x,w,Q in L])
    print(f"| {lab} | {n} | {sum(w for *_,w,_ in L)} | {s.sum():.0f}u | {(s*g).sum():+.0f}u | {(s*g).sum()/s.sum():+.0%} | {(s*v).sum()/s.sum():+.1%} |")
H="| | bets | won | staked | profit | ROI | value v BSP |\n|---|---|---|---|---|---|---|"
B=[r for r in R if r[3]>=r[4]]
print(f"{len(R)} runners to {last}, {len(B)} opening bets, {sum(1 for r in B if r[7])} cut 3%+ inside ten minutes\n")
for k,sec in ((2,20),(3,30),(4,60)):
    under=[r for r in B if r[7] and r[7][k]<r[4]]
    print(f"\n{sec} SECONDS after the open: {len(under)} of {len(B)} opening bets already under our minimum\n"+H)
    show("held over the minimum, at the price then",[(r[2],(r[7][k] if r[7] else r[3]),r[5],r[6]) for r in B if not(r[7] and r[7][k]<r[4])])
    for a,b in ((0,.03),(.03,.06),(.06,.10),(.10,.20),(.20,.9)):
        show(f"cut to {a:.0%}-{b:.0%} under it, taken there",[(r[2],r[7][k],r[5],r[6]) for r in under if r[4]*(1-b)<=r[7][k]<r[4]*(1-a)])
print("\nTHE WHOLE CHANGE, bot at 20 seconds: what a lower minimum adds\n"+H)
for half,(lo,hi) in {"2026":("0","9"),"Jan-Jun":("0","2026-07"),"Jul-Dec":("2026-07","9")}.items():
    for g in (.03,.06,.10):
        A=[(r[2],r[3],r[5],r[6]) for r in R if r[4]*(1-g)<=r[3]<r[4] and lo<=r[1]<hi and not(r[7] and r[7][2]<r[4]*(1-g))]
        Z=[(r[2],r[7][2],r[5],r[6]) for r in B if r[7] and r[4]*(1-g)<=r[7][2]<r[4] and lo<=r[1]<hi]
        show(f"{half}, {g:.0%} lower: opened under it",A); show(f"{half}, {g:.0%} lower: opened over, cut under (saved)",Z)
