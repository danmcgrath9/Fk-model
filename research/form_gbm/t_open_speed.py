"""Where the seconds go at each TAB open: open -> BetMatic fires -> bot has it -> page checked -> first price -> placed -> TAB answers."""
import re,glob,csv,os,collections,statistics as st,datetime as dt
from zoneinfo import ZoneInfo
S='/tmp/claude-0/s/108683065754/scratchpad/'; Z=ZoneInfo('Australia/Melbourne'); nn=lambda s:re.sub(r'[^a-z]','',s.lower())
op={}
for f in sorted(glob.glob(S+'bw-watch*.md'),key=os.path.getmtime,reverse=True)[:6]:
    t=open(f).read()
    if 'CSV-BEGIN' not in t: continue
    for r in csv.DictReader(t.split('CSV-BEGIN',1)[1].split('CSV-END')[0].strip().split('\n')):
        m=re.match(r'([\d.]+):(-?[\d.]+)',r.get('tab_first') or '')
        if not m or float(m[1])<=1.01 or not r.get('jump_utc'): continue
        try: j=dt.datetime.fromisoformat(r['jump_utc'].replace('Z','+00:00'))
        except ValueError: continue
        if j.tzinfo is None: j=j.replace(tzinfo=dt.timezone.utc)
        o=(j+dt.timedelta(minutes=float(m[2]))).astimezone(Z); k=(r['date'],nn(r['track']),int(r['race']))
        if k not in op or o<op[k]: op[k]=o
sec=lambda s:(lambda h,m,x:int(h)*3600+int(m)*60+float(x))(*s.split(':')); cur=None; O={}
for l in open(S+'speed_all.log').read().split('\n'):
    l=re.sub(r'^[0-9TZ:.-]* ','',l); m=re.search(r'fk-(\d{4}-\d\d-\d\d)-([a-z]+)-r(\d+)-n(\d+)-s1',l)
    if m: cur=(m[1],m[2],int(m[3])); O.setdefault(cur,{})
    m=re.search(r'triggered_at=(\d{4}-\d\d-\d\d)T(\d\d:\d\d:\d\d\.?\d*)',l)
    if m: O[cur]['fire']=min(O[cur].get('fire',9e9),sec(m[2]))
    if 'steps:' in l:
        for x in l.split('steps:',1)[1].split('|'):
            y=re.match(r'\s*(\d\d:\d\d:\d\d) (.*)',x)
            if y:
                for n,p in (('page','Checking the odds'),('price',r'FWIN price=(?!0 )\d'),('add','Add Tasks')):
                    if re.search(p,y[2]): O[cur][n]=min(O[cur].get(n,9e9),sec(y[1]))
R=[]
for k,o in O.items():
    q=op.get(k)
    if q and 'price' in o:
        s=q.hour*3600+q.minute*60+q.second
        R.append((o['fire']-s,o['page']-s,o['price']-o['page'],o['price']-s,k))
R.sort(key=lambda r:r[3])
if __name__=='__main__':
    print('open>fire | open>page | wait for price | open>price')
    for r in R: print(*[round(x) for x in r[:4]],r[4][0][5:],*r[4][1:])
    G=[r for r in R if -5<r[0]<60 and r[4][1]!='pinjarra']; med=lambda i:round(st.median(r[i] for r in G),1)
    print(len(G),'races without Pinjarra: open>fire',med(0),'open>page',med(1),'wait',med(2),'open>price',med(3))
    def corr(a,b):
        ma,mb=st.mean(a),st.mean(b); return round(sum((x-ma)*(y-mb) for x,y in zip(a,b))/(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))**.5,2)
    n=collections.Counter()
    for f in glob.glob('data/*_bets/20*-betmatic-preopen-ledger.csv'):
        for r in csv.DictReader(open(f)):
            m=re.match(r'fk-(\d{4}-\d\d-\d\d)-([a-z]+)-r(\d+)-',r.get('label',''))
            if m and r.get('notification_ids'): n[(m[1],m[2],int(m[3]))]+=1
    print('corr: page delay v wait',corr([r[1] for r in G],[r[2] for r in G]),'| orders v wait',corr([n[r[4]] for r in G],[r[2] for r in G]))
    ab={k:O[k]['fire'] for k in O if 'fire' in O[k]}; near=lambda r:sum(1 for k,v in ab.items() if k!=r[4] and k[1]==r[4][1] and abs(v-ab[r[4]])<20)
    for lab,c in (('another race opened within 20s',True),('on its own',False)):
        X=[r for r in G if (near(r)>0)==c]
        if X: print(lab,len(X),'races, median wait',st.median(r[2] for r in X),'open>price',st.median(r[3] for r in X))
    b=collections.Counter('0-4' if r[2]<5 else '5-9' if r[2]<10 else '10-14' if r[2]<15 else '15+' for r in G); print(dict(b))
