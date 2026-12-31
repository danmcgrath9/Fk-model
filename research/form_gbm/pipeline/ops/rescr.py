# rescr.py: every open race with a scratching since we priced it: re-spread our chances over the horses left and see what is a bet at TAB's price NOW.
import csv,io,glob,json,os,re,shutil,subprocess,sys,time,collections
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/108683065754/scratchpad/'; R='/home/user/fk-model/'; T=S+'rescr/'; n=lambda s:re.sub('[^a-z0-9]','',s.lower().split('(')[0] if False else s.lower())
AL={'murraybridgegh':'murraybridge','fanniebay':'darwin','pioneerpark':'alicesprings','yarraglen':'yarravalley'}
f=next(p for p in sorted((S+x for x in('bw-watch-all.md','bw-watch-prev.md') if os.path.exists(S+x)),key=os.path.getmtime,reverse=True) if 'CSV-END' in open(p).read()); shutil.copy(f,S+'rescr-feed.md')
BW=collections.defaultdict(list)
for r in csv.DictReader(io.StringIO(open(f).read().split('CSV-BEGIN')[-1].split('CSV-END')[0].strip())): BW[(r['date'],n(r['track']))].append(r)
now=time.time(); import calendar
mins=lambda r:(calendar.timegm(time.strptime(r['jump_utc'][:16],'%Y-%m-%dT%H:%M'))-now)/60
shutil.rmtree(T,ignore_errors=True)
def one(a):
    D,P,tag,vic,st=a; ven=P[11:]; day=P[:10]; k=n(ven); k=AL.get(k,k); X=BW.get((day,k),[]); live=[r for r in X if r['tab_first'] and float(r['tab_first'].split(':')[0])>1.01]
    if not live: return []
    d=T+P+'/'; os.makedirs(d+'data/live_bets',exist_ok=True); shutil.copytree(R+'research/form_gbm',d+'research/form_gbm',ignore=lambda p,fs:[x for x in fs if os.path.isdir(os.path.join(p,x)) or not x.endswith('.py')]); L=d+'data/live_bets/'
    for g in glob.glob(D+P+'-*')+glob.glob(R+('data/live_bets/' if vic else 'data/state_bets/')+P+'-*'): os.path.isfile(g) and shutil.copy(g,L)
    vf=f'{L}{P}-{tag}-v6.json'; v=json.load(open(vf)); have={(int(x['race']),n(x['horse'])) for x in v}; en=L+P+'-entry-numbers.txt'; E=[l.rstrip('\n').split('|') for l in open(en)] if os.path.exists(en) else []
    pr=L+P+'-prices.txt'; PL=open(pr).read().split('\n') if os.path.exists(pr) else []
    out=[]; races=sorted({r['race'] for r in live},key=int); chg={}; flag=collections.defaultdict(list)
    was={(q[0],n(q[2])) for q in E if len(q)==5 and q[4]=='True'}|{(q[0].strip(),n(q[1])) for l in PL for q in [l.split(',')] if len(q)>2 and q[2].strip().upper().startswith('SCR')}
    for rc in races:
        F=[r for r in X if r['race']==rc]; scr=[r for r in F if r['scr_min']]; new=[r for r in scr if (rc,n(r['name'])) not in was and r['emergency']!='1']
        ems=sorted([r for r in F if r['emergency']=='1' and not r['scr_min']],key=lambda r:int(r['number'])); slots=len([r for r in scr if r['emergency']!='1'])
        ein=ems[:slots]; chg[rc]=(new,ein)
        for r in scr: PL.append(f"{rc}, {r['name']}, SCR")
        gone={n(r['name']) for r in scr}|{n(e['name']) for e in ems[slots:]}; un=[e for e in ein if (int(rc),n(e['name'])) not in have]; Q={e['name']:.8/float(e['tab_t1'] or 51) for e in un}
        rest=sum(x.get('p_model',x['p']) for x in v if int(x['race'])==int(rc) and n(x['horse']) not in gone and (rc,n(x['horse'])) not in was)
        for e in ein:
            for q in E:
                if len(q)==5 and q[0]==rc and n(q[2])==n(e['name']): q[3]='False'
            if (int(rc),n(e['name'])) not in have:
                ps=sorted(x.get('p_model',x['p']) for x in v if int(x['race'])==int(rc)); t=next((x for x in v if int(x['race'])==int(rc)),None)
                if t:
                    # an emergency we never rated: give it the market's chance now, scaled to the field
                    w=float(e['tab_t1'] or 51); p=Q[e['name']]*rest/(1-sum(Q.values())); v.append(dict(t,horse=e['name'],p=p,p_model=p)); flag[rc].append(f"{e['name']} ${w:g}")
    open(pr,'w').write('\n'.join(PL)); 
    if E: open(en,'w').write('\n'.join('|'.join(q) for q in E)+'\n')
    json.dump(v,open(vf,'w')); env=dict(os.environ,FK_SHADE='0.9975' if st in('QLD','WA') else '0.9025')
    if not vic: env['FK_MAX_OURS']='30' if st=='NSW' else '15'
    q=subprocess.run(['python3.13','betmatic_orders.py',P,tag,d+'o.csv','--no-blend'],cwd=d+'research/form_gbm',env=env,capture_output=True,text=True)
    if q.returncode: return [('ERR',P,q.stderr[-300:])]
    O=list(csv.DictReader(open(d+'o.csv'))); old=list(csv.DictReader(open(R+('data/live_bets/' if vic else 'data/state_bets/')+P+'-betmatic-preopen.csv')))
    for rc in races:
        new,ein=chg[rc]; F={n(r['name']):r for r in X if r['race']==rc}; m=min(mins(r) for r in F.values())
        new=[r for r in new if r['tab_first'] and float(r['tab_first'].split(':')[0])>1.01]
        if m<3 or not new: continue
        hs=[]; 
        for h in dict.fromkeys(o['horse'] for o in O if o['race']==rc):
            r=F.get(n(h)); 
            if not r or not r['tab_t1']: continue
            w=float(r['tab_t1']); st_=[o for o in O if o['race']==rc and o['horse']==h]; lo=min(float(o['min_odds']) for o in st_); hi=float(st_[0]['max_odds']); d_=sum(float(o['stake_dollars']) for o in st_ if float(o['min_odds'])<=w+1e-9) if w<=hi else 0
            op=float(r['tab_first'].split(':')[0]) if r['tab_first'] else 0; o0=[float(o['min_odds']) for o in old if o['race']==rc and o['horse']==h]; hs.append((h,op,w,lo,float(st_[0]['our_price']),d_,bool(o0) and op>=min(o0),min(o0) if o0 else 0))
        out.append((day,P,rc,round(m),[(r['name'],float(r['tab_first'].split(':')[0]) if r['tab_first'] else 0) for r in new],flag.get(rc,[]),hs))
    return out
J=[]
for day in ('2026-12-31','2027-01-01','2027-01-02','2027-01-03'):
    for D,vic in ((R+'data/live_bets/',1),(S+'states/data/live_bets/',0)):
        for vf in sorted(glob.glob(D+day+'-*-v6.json')):
            m=re.match(r'(.+)-(g1|r\d{8})-v6.json',os.path.basename(vf)); 
            if not m or (vic!= (m[2]!='g1')): continue
            P=m[1]; g=glob.glob(R+('data/live_bets/' if vic else 'data/state_bets/')+P+'-betmatic-preopen.csv')
            if not g: continue
            st='VIC' if vic else (re.search(r'\((QLD|NSW|SA|WA|TAS|NT)\)',open(R+'data/state_bets/'+P+'-prices.txt').readline()) or [0,'NSW'])[1]; J.append((D,P,m[2],vic,st))
with ThreadPoolExecutor(3) as ex: A=[x for r in ex.map(one,J) for x in r]
json.dump(A,open(S+'rescr.json','w')); print(time.strftime('feed %H:%M utc',time.gmtime(os.path.getmtime(f))),len(J),'meetings',len(A),'races')
for x in A:
    if x[0]=='ERR': print(x); continue
    b=[h for h in x[6] if h[5]>0 and not h[6] and not(h[7] and h[2]>=h[7])]
    if b: print(x[1],'R'+x[2],f'{x[3]}min','out',x[4],'EM in',x[5]); [print('    BET',h[0],'open',h[1],'now',h[2],'min',h[3],'ours',h[4],'$',h[5],'old min',h[7]) for h in b]
# paper log: the first time a scratching makes a bet of an open race, at TAB's price then (founder, 31 Dec: keep track of everything). Nothing is sent.
L=S+'after-scr.csv'; seen={tuple(l.split(',')[1:4]) for l in open(L)} if os.path.exists(L) else set()
with open(L,'a') as fo:
    for x in A:
        if x[0]=='ERR': continue
        for h in x[6]:
            if h[5]>0 and not h[6] and not(h[7] and h[2]>=h[7]) and (x[1],x[2],h[0]) not in seen: fo.write(','.join(map(str,(time.strftime('%Y-%m-%dT%H:%MZ',time.gmtime()),x[1],x[2],h[0],h[1],h[2],h[3],h[4],h[5],'emergency guessed' if x[5] else '')))+'\n')
