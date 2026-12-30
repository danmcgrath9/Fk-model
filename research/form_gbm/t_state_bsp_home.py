"""If each state ran only its own Betfair rules (Victoria its seven): 2026 units, a horse in two of the rules counted once."""
import sys, types, numpy as np
sys.argv=['x']+sys.argv[1:]
src=open('/home/user/fk-model/research/form_gbm/t_state_bsp_scan2.py').read().split('q = 1 / np.where')[0]
exec(src)
B=lambda a,b:(bsp>=a)&(bsp<b)
D=lambda x:ho&(bsp>=x*op)
F=lambda x:ho&(bsp*x<=op)
S=lambda x:bsp>=x*ours
W=lambda x:ours>=x*bsp
R={'VIC':[('B',B(3,5)&F(1.5)),('B',B(4,7)&W(1.6)),('L',B(25,40)&W(1.6)),('L',B(25,40)&D(2)),('L',B(8,12)&F(1.5)),('L',B(12,15)&D(1.25)),('B',B(4,7)&F(1.5))],
'NSW':[('B',B(25,40)&D(1.25)&S(1.25)&metro),('B',B(8,12)&D(1.25)&S(1.25)&(mrank>=4)),('L',B(4,7)&F(1.25)&(ours<bsp)&~sat),('B',B(25,40)&S(1.5)&metro)],
'QLD':[('L',B(8,12)&S(1.5)),('B',B(15,25)&D(1.25)&S(1.25)&(field<=8)),('L',B(3,5)&F(1.25)&(orank==1)),('B',B(4,7)&D(1.5)&(field<=8))],
'WA':[('L',B(25,40)&W(1.25)),('B',B(8,12)&W(1.5)),('B',B(8,12)&W(1.25)&(dist<1200)),('L',B(25,40)&D(1.25)&W(1.25))],
'SA':[('B',B(12,15)&W(1.5)),('L',B(12,15)&S(1.25)),('B',B(15,25)&F(1.25)&W(1.25)),('L',B(4,7)&D(2)),('L',B(1.5,3)&W(1.25)&(field<=8))],
'TAS':[('L',B(15,25)&D(1.5)),('B',B(12,15)&D(1.25)&S(1.25)),('L',B(8,12)&D(1.25)&(field<=8))],
'NT':[('L',B(15,25)&S(1.25)),('L',B(8,12)&D(1.25)&(field>=9)&(field<=11)),('L',B(5,8)&D(1.25)&S(1.25)&(field<=8)),('L',B(3,5)&D(1.25)&(dist>=1200)&(dist<1600))]}[state]
Lm=np.zeros(len(ri),bool);Bm=Lm.copy()
for s,m in R:
    if s=='L': Lm|=m
    else: Bm|=m
y=base&(date>='2026-01-01'); o=base&(date<'2026-01-01')&(date>='2025-07-01')
u=np.where(Lm,PL['Lay'],0)+np.where(Bm,PL['Back'],0); n=Lm.astype(int)+Bm
mo=sorted({d[:7] for d in date[y]}); ms=[u[y&np.char.startswith(date,k)].sum() for k in mo]
print(state,'bets',int(n[y].sum()),'2026 %+.0fu'%u[y].sum(),'thirds',[round(u[y&t].sum()) for t in T],'months up',sum(x>0 for x in ms),len(ms),'| Jul-Dec25 %+.0fu on %d'%(u[o].sum(),n[o].sum()),'last',max(date[y]))
print('   each',[(s,int((m&y).sum()),round(PL['Lay' if s=='L' else 'Back'][m&y].sum())) for s,m in R])
