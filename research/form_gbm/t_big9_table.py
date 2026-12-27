import pickle,glob,collections
O={}; [O.update(pickle.load(open(f,"rb"))) for f in glob.glob("big3m_*.pkl")]
BIG=["tab","sportsbet","betdeluxe","pointsbet","neds","ladbrokes","unibet","betr","palmerbet"]; U=50; M=sorted({k[2] for k in O}); S=["VIC","NSW","QLD","SA","WA","TAS","NT"]
def T(f,c): return sum(v[c] for k,v in O.items() if f(k))*U
print("states",sorted({k[0] for k in O}))
print("FULL | month | "+" | ".join(BIG)+" | profit | staked | ROI | MBL profit | MBL staked")
for m in M+[None]:
    f=lambda k:m is None or k[2]==m; c=lambda k:f(k) and k[0] in("VIC","NSW","QLD")
    print(m,"|"," | ".join(f"{T(lambda k:f(k) and k[1]==b,2):,.0f}" for b in BIG),f"| {T(f,2):,.0f} | {T(f,1):,.0f} | {T(f,2)/T(f,1):+.0%} | {T(c,4):,.0f} | {T(c,3):,.0f}")
print("\nby bookie: full profit, staked, ROI, bets, months up | MBL profit, staked, ROI")
for b in BIG:
    f=lambda k:k[1]==b; c=lambda k:f(k) and k[0] in("VIC","NSW","QLD"); print(b,f"{T(f,2):,.0f} {T(f,1):,.0f} {T(f,2)/T(f,1):+.0%} {T(f,0)/U:.0f} {sum(T(lambda k:f(k) and k[2]==m,2)>0 for m in M)}/{len(M)} | {T(c,4):,.0f} {T(c,3):,.0f} {T(c,4)/T(c,3):+.0%} {sum(T(lambda k:c(k) and k[2]==m,4)>0 for m in M)}/{len(M)}")
print("\nby state full / MBL")
for s in S: f=lambda k:k[0]==s; print(s,f"{T(f,2):,.0f} {T(f,1):,.0f} | {T(f,4):,.0f} {T(f,3):,.0f}")