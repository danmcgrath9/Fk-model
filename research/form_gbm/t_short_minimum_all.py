"""Every price range and state: what lowering (or raising) our minimum adds or drops (founder, 29 Dec 2026: "Do all the testing for others as well")."""
import sys; sys.path.insert(0,"/tmp/claude-0/s/108683065754/scratchpad/shortmin"); from an import *
BD=((0,3),(3,4),(4,5),(5,6),(6,7.5),(7.5,10),(10,15),(15,20),(20,60)); G=(.02,.03,.05,.08,.10)
ALLP=lambda st,d:True
def add(a,b,g,f=ALLP): return [(stk(p,m*(1-g)),t,w) for st,d,p,t,m,w,mo in rows if a<=m<b and m*(1-g)<=t<m and stk(p,m*(1-g))>0 and f(st,d)]
def drop(a,b,g,f=ALLP): return [(total(p,t,m),t,w) for st,d,p,t,m,w,mo in rows if a<=m<b and m<=t<m*(1+g) and f(st,d)]
P=lambda L: sum(pl(a,x,w) for a,x,w in L); SK=lambda L: sum(a for a,_,_ in L)
c=lambda L: f"{len(L)} bets {P(L):+.0f}u ({P(L)/max(SK(L),1e-9):+.0%})" if L else "0"
h1=lambda st,d:d<"2026-07"; h2=lambda st,d:d>="2026-07"
nm=lambda a,b: f"${a:g} to ${b:g}" if a else f"under ${b:g}"
print("LOWER: the extra bets, whole year\n| our minimum | "+" | ".join(f"{g:.0%} lower" for g in G)+" |\n|---|"+"---|"*len(G))
for a,b in BD: print(f"| {nm(a,b)} | "+" | ".join(c(add(a,b,g)) for g in G)+" |")
print("\nLOWER: Jan-Jun then Jul-Dec\n| our minimum | 3% Jan-Jun | 3% Jul-Dec | 5% Jan-Jun | 5% Jul-Dec |\n|---|---|---|---|---|")
for a,b in BD: print(f"| {nm(a,b)} | "+" | ".join(c(add(a,b,g,f)) for g in (.03,.05) for f in (h1,h2))+" |")
print("\nRAISE: bets just over the minimum that a higher minimum would DROP\n| our minimum | up to 5% over | up to 10% over | 5% Jan-Jun | 5% Jul-Dec |\n|---|---|---|---|---|")
for a,b in BD: print(f"| {nm(a,b)} | {c(drop(a,b,.05))} | {c(drop(a,b,.10))} | {c(drop(a,b,.05,h1))} | {c(drop(a,b,.05,h2))} |")
print("\nBY STATE, 5% lower\n| state | min under $5 | Jul-Dec | $5 to $7.50 | Jul-Dec | $7.50 to $15 | Jul-Dec | $15+ | Jul-Dec |\n|---|"+"---|"*8)
for s in ("VIC","NSW","QLD","WA","SA","TAS","NT"):
    print(f"| {s} | "+" | ".join(c(add(a,b,.05,(lambda st,d,s=s,lo=lo:st==s and d>=lo))) for a,b in ((0,5),(5,7.5),(7.5,15),(15,60)) for lo in ("2026","2026-07"))+" |")
print("\nHONEST TEST: pick each range's best setting on Jan-Jun, score it on Jul-Dec")
tot=0; st_=0
for a,b in BD:
    best=max((0,)+G,key=lambda g:P(add(a,b,g,h1)) if g else 0); L=add(a,b,best,h2) if best else []; tot+=P(L); st_+=SK(L); print(f"  {nm(a,b)}: picked {best:.0%}, then {c(L)}")
print(f"  total Jul-Dec {tot:+.0f}u on {st_:.0f}u"); t2=0; s2=0
for a,b in BD:
    best=max((0,)+G,key=lambda g:P(add(a,b,g,h2)) if g else 0); L=add(a,b,best,h1) if best else []; t2+=P(L); s2+=SK(L)
print(f"  the other way (pick on Jul-Dec, score on Jan-Jun) {t2:+.0f}u on {s2:.0f}u")
print("\n$3 to $4 only, 5% lower, by state and quarter\n"+H)
for s in ("VIC","NSW","QLD","WA","SA","TAS","NT"): show(s,add(3,4,.05,lambda st,d,s=s:st==s))
for n,lo,hi in (("Jan-Mar","2026-01","2026-04"),("Apr-Jun","2026-04","2026-07"),("Jul-Sep","2026-07","2026-10"),("Oct-Dec","2026-10","2027")): show(n,add(3,4,.05,lambda st,d:lo<=d<hi))
