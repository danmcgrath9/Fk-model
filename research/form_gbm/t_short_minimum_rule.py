import sys; sys.path.insert(0,"/tmp/claude-0/s/108683065754/scratchpad/shortmin"); from an import *
def new(a,b,g,f=lambda st,d:True): # horses let in when minimums between a and b drop by g; stake = one extra step sized at the new minimum
    return [(stk(p,m*(1-g)),t,w) for st,d,p,t,m,w,mo in rows if a<=m<b and m*(1-g)<=t<m and stk(p,m*(1-g))>0 and f(st,d)]
print("By OUR MINIMUM (what an order can see): extra bets only\n"+H)
for a,b in ((0,3),(3,4),(4,5),(5,7.5),(7.5,99)):
    for g in (.03,.05,.08): show(f"minimum ${a:g}-${b:g}, lowered {g:.0%}",new(a,b,g))
print("\nMinimum under $5, lowered 5%: by state\n"+H)
for s in ("VIC","NSW","QLD","WA","SA","TAS","NT"): show(s,new(0,5,.05,lambda st,d:st==s))
print("\nMinimum under $5, lowered 5%: by quarter\n"+H)
for n,lo,hi in (("Jan-Mar","2026-01","2026-04"),("Apr-Jun","2026-04","2026-07"),("Jul-Sep","2026-07","2026-10"),("Oct-Dec","2026-10","2027")): show(n,new(0,5,.05,lambda st,d:lo<=d<hi))
print("\nMinimum $5-$7.50, lowered 5%: by quarter\n"+H)
for n,lo,hi in (("Jan-Mar","2026-01","2026-04"),("Apr-Jun","2026-04","2026-07"),("Jul-Sep","2026-07","2026-10"),("Oct-Dec","2026-10","2027")): show(n,new(5,7.5,.05,lambda st,d:lo<=d<hi))
print("\nSaved misses: opening bets with a minimum under $5, taken at 2.5% / 5% under it, first-step stake\n"+H)
for a,b in ((0,5),(5,7.5)):
  for g in (.025,.05): show(f"min ${a:g}-${b:g}, taken {g:.1%} under",[(stk(p,m*.95),m*(1-g),w) for st,d,p,t,m,w,mo in rows if a<=m<b and t>=m and stk(p,m*.95)>0])
