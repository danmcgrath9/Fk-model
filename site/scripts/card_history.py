# Lists every tip taken off (or added late to) a Mercer card, from the git history of fk-model. Run in a full clone of fk-model:
#   python3 scripts/card_history.py  ->  writes /tmp/withdrawn.json; copy the fields into lib/amendments.json
import subprocess,json,re
from datetime import datetime,timezone,timedelta
def run(*a): return subprocess.run(a,capture_output=True,text=True).stdout
MEL=timezone(timedelta(hours=11))
MONTHS="january february march april may june july august september october november december".split()
def dates(txt):
    m=[i+1 for i,x in enumerate(MONTHS) if x in txt.lower()][0]; nums=[int(n) for n in re.findall(r'\d+',txt)]
    if len(nums)==2 and nums[1]>nums[0]: nums=list(range(nums[0],nums[1]+1))
    return [(2026,m,d) for d in nums]
def jump(d,t):
    mm=re.match(r'(\d+):(\d+)\s*([AP]M)?',t or '',re.I)
    if not mm: return None
    h=int(mm.group(1))%12+(12 if (mm.group(3) or '').upper()=='PM' else 0)
    return datetime(d[0],d[1],d[2],h,int(mm.group(2)),tzinfo=MEL)
files=[l for l in run('git','ls-tree','--name-only','HEAD','branding/mercer-tipping/').split() if re.search(r'card_.+_mercer_now\.json$',l)]
out=[]
for f in sorted(files):
    revs=[r.split() for r in run('git','log','--format=%H %cI','--',f).split('\n') if r.strip()][::-1]
    vers=[]
    for h,t in revs:
        try: c=json.loads(run('git','show',f'{h}:{f}'))
        except Exception: continue
        vers.append((datetime.fromisoformat(t).astimezone(MEL),c))
    final=vers[-1][1]; ds=dates(final['date'])
    def key(m,b): return (m['name'],b['race'],b['horse'])
    fin={key(m,b) for m in final['meetings'] for b in m['bets']}
    first={}; last={}
    for i,(w,c) in enumerate(vers):
        for m in c['meetings']:
            if re.search('paper',m['name'],re.I): continue
            for b in m['bets']:
                k=key(m,b); first.setdefault(k,(w,b)); last[k]=(i,b)
    for k,(w,b) in first.items():
        i,lb=last[k]
        # race date: if card covers 2 days we can't tell; use the one where jump > w if possible
        jd=[jump(d,lb.get('time')) for d in ds]; j=jd[-1] if len(jd)>1 and jd[0] and jd[0]<w else jd[0]
        removed=vers[i+1][0] if k not in fin and i+1<len(vers) else None
        added_late = j and w>=j
        removed_late = removed and j and removed>=j
        if k not in fin or added_late:
            out.append(dict(card=f.split('/')[-1],date=j.strftime('%Y-%m-%d') if j else None,meeting=k[0],race=k[1],horse=k[2],time=lb.get('time'),price=lb.get('price'),units=lb.get('units'),
              published=w.strftime('%Y-%m-%dT%H:%M'),removed=removed.strftime('%Y-%m-%dT%H:%M') if removed else None,in_final=k in fin,
              counted=bool(removed_late or (added_late and k not in fin)), flag=('removed after the jump' if removed_late else 'added after the jump' if added_late else 'removed before the jump')))
for o in out: print(o)
json.dump(out,open('/tmp/withdrawn.json','w'),indent=1)
