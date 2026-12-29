import json,sys,numpy as np
sys.path.insert(0,"/home/user/fk-model/research/form_gbm"); import stake_rule
R=json.load(open("/tmp/claude-0/s/108683065754/scratchpad/shortmin/runners.json")); DED=.16; T=(1.,1.25,1.5)
S={"QLD":1.05,"WA":1.05}
rows=[]
for st,d,p,t,mo,w,o1,f in R:
    m115=mo*(1.15/1.2)**(1/.78); m=m115 if m115<4 else mo          # live: 1.15 edge while the price is under $4
    rows.append((st,d,p,t,m,w,mo))
def stk(p,x): return stake_rule.stake(p**.82*x**-.22,x)
def total(p,t,m):
    ts=[m*k for k in T if m*k<6/p]; tot=prev=0.
    for k,a in enumerate(ts):
        tp=ts[k+1] if k+1<len(ts) else a; s=stk(p,tp); add=max(0.,s-prev); prev=max(prev,s)
        if t>=a: tot+=add
    return tot
pl=lambda s,x,w: s*(x-1)*(1-DED) if w else -s
def show(name,L):
    n=len(L); s=sum(a for a,_,_ in L); 
    if not n: print(f"| {name} | 0 |"); return
    g=sum(pl(a,x,w) for a,x,w in L); flat=np.mean([pl(1,x,w) for a,x,w in L]); se=np.std([pl(1,x,w) for a,x,w in L])/n**.5
    print(f"| {name} | {n} | {sum(w for *_,w in L)} | {s:.0f}u | {g:+.0f}u | {g/s:+.0%} | {flat:+.0%} ± {se:.0%} |")
H="| | bets | won | staked | profit | ROI | flat ROI |\n|---|---|---|---|---|---|---|"
B=(("open under $4",0,4),("$4 to $5",4,5),("$5 to $7.50",5,7.5),("$7.50 and up",7.5,99))
if __name__=="__main__":
    print("NOW: opening bets by TAB's first price\n"+H)
    for n,a,b in B+(("all",0,99),): show(n,[(total(p,t,m),t,w) for st,d,p,t,m,w,mo in rows if t>=m and a<=t<b])
    for half,(lo,hi) in {"ALL 2026":("0","9"),"Jan-Jun":("0","2026-07"),"Jul-Dec":("2026-07","9")}.items():
        print(f"\nA. HORSES A LOWER MINIMUM WOULD LET IN (opened under it), {half}\n"+H)
        for n,a,b in B:
            for g0,g1 in ((0,.025),(.025,.05),(.05,.075),(.075,.10)):
                show(f"{n}, {g0:.1%}-{g1:.1%} under",[(max(stk(p,t),.01),t,w) for st,d,p,t,m,w,mo in rows if m*(1-g1)<=t<m*(1-g0) and a<=t<b and lo<=d<hi])
    print("\nB. OPENING BETS, taken a little under the minimum instead (what a saved miss is worth)\n"+H)
    for n,a,b in B:
        for near,lab in ((1.10,"opened within 10% of minimum"),(9,"every opening bet")):
            for g in (0,.025,.05,.10):
                show(f"{n}, {lab}, taken {g:.1%} under",[(stk(p,m*(1-g)),m*(1-g),w) for st,d,p,t,m,w,mo in rows if m<=t<m*near and a<=t<b])
