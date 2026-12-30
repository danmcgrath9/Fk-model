# respread1.py PREFIX TAG STATE RACE "Horse" K : one of our top 3 is scratched before the open. Re-price that race on the horses left
# (an emergency that can now get a start keeps a small share), check every other race is unchanged, write the cancel and send files.
import csv,json,os,re,subprocess,sys,shutil,collections
P,tag,st,rc,h,K=sys.argv[1:7]; S='/tmp/claude-0/s/108683065754/scratchpad/'; R='/home/user/fk-model/'; B=S+'low5/'; BL=B+'data/live_bets/'; D=R+('data/live_bets/' if st=='VIC' else 'data/state_bets/')
n=lambda s:re.sub('[^a-z0-9]','',s.lower()); src=(S+'data/live_bets/' if st=='VIC' else S+'states/data/live_bets/')
import glob
for f in glob.glob(src+P+'*')+glob.glob(D+P+'*'): shutil.copy(f,BL)
shutil.copy(R+'research/form_gbm/betmatic_orders.py',B+'research/form_gbm/')
hit=0
for f in (D+P+'-prices.txt',BL+P+'-prices.txt'):
    L=open(f).read().split('\n')
    for i,l in enumerate(L):
        q=[x.strip() for x in l.split(',')]
        if len(q)>2 and q[0]==rc and n(q[1])==n(h): L[i]=f'{rc}, {q[1]}, SCR'; hit+=1
    open(f,'w').write('\n'.join(L))
assert hit==2,('horse not in prices',hit)
vf=BL+f'{P}-{tag}-v6.json'; v=json.load(open(vf)); em=[l.split('|')[2] for l in open(BL+P+'-entry-numbers.txt') if l.startswith(rc+'|') and l.strip().split('|')[3:]==['True','False']]
if em:
    ps=sorted(x.get('p_model',x['p']) for x in v if x['race'] in(rc,int(rc)) and n(x['horse'])!=n(h)); r=sum(ps[:len(ps)//2])/(len(ps)//2); t=next(x for x in v if x['race'] in(rc,int(rc)))
    v.append(dict(t,horse='Emergency Reserve',p=r,p_model=r)); json.dump(v,open(vf,'w')); print('emergency',em,'reserve share',round(r,3))
env=dict(os.environ,FK_SHADE='0.9975' if st in('QLD','WA') else '0.9025'); 
if st!='VIC': env['FK_MAX_OURS']='30' if st=='NSW' else '15'
o=B+P+'-re.csv'; q=subprocess.run(['python3.13','betmatic_orders.py',P,tag,o,'--no-blend'],cwd=B+'research/form_gbm',env=env,capture_output=True,text=True); assert not q.returncode,q.stderr[-400:]
cur=list(csv.DictReader(open(D+P+'-betmatic-preopen.csv'))); new=list(csv.DictReader(open(o))); jm={c['race']:c['jump'] for c in cur}
key=lambda x:(x['race'],x['horse'],x['min_odds'],x['max_odds'],x['stake_units']); a=sorted(key(x) for x in cur if x['race']!=rc); b=sorted(key(x) for x in new if x['race']!=rc)
assert a==b,('other races changed',set(a)^set(b))
rows=[dict(x,jump=jm.get(rc,'')) for x in new if x['race']==rc]; assert all(x['number'] for x in rows)
W=lambda f,R_,h_:(lambda w:(w.writeheader(),w.writerows(R_)))(csv.DictWriter(open(f,'w',newline=''),fieldnames=h_,lineterminator='\n'))
led=list(csv.DictReader(open(D+P+'-betmatic-preopen-ledger.csv'))); can=[x for x in led if x['race']==rc and n(x['horse'])!=n(h)]
W(R+f'data/state_bets/{K}-cancel.csv',can,list(led[0])); W(R+f'data/state_bets/{K}.csv',rows,list(cur[0]))
W(D+P+'-betmatic-preopen.csv',[x for x in cur if int(x['race'])<int(rc)]+rows+[x for x in cur if int(x['race'])>int(rc)],list(cur[0])); W(D+P+'-betmatic-preopen-ledger.csv',[x for x in led if x['race']!=rc],list(led[0]))
print('cancel',len(can),'send',len(rows)); [print(x['number'],x['horse'],x['min_odds'],x['stake_units'],'ours',x['our_price']) for x in rows]
