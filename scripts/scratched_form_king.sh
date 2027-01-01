#!/bin/bash
# scrfk.sh "ST:DATE[,DATE]" ... : Form King's stored runner lists (after a fk-allstates pull with force=yes) against our waiting orders. Waits for the pulls. Own folder: never touches S/st.
cd /home/user/fk-model; S=/tmp/claude-0/s/108683065754/scratchpad; W=repos/danmcgrath9/Fk-model/actions
for i in $(seq 1 120); do n=$(gh api "$W/workflows/fk-allstates.yml/runs?per_page=4" --jq '[.workflow_runs[]|select(.status!="completed")]|length'); [ "$n" = 0 ] && break; sleep 10; done
gh api "$W/workflows/fk-allstates.yml/runs?per_page=2" --jq '.workflow_runs[]|"pull \(.id) \(.conclusion)"'
for a in "$@"; do ST=${a%%:*}; D=${a#*:}; b=$(gh api "$W/workflows/fk-state-inputs.yml/runs?per_page=1" --jq '.workflow_runs[0].id')
 gh api -X POST $W/workflows/fk-state-inputs.yml/dispatches -f ref=main -f "inputs[state]=$ST" -f "inputs[dates]=$D" >/dev/null
 for i in $(seq 1 20); do sleep 3; R=$(gh api "$W/workflows/fk-state-inputs.yml/runs?per_page=1" --jq '.workflow_runs[0].id'); [ "$R" != "$b" ] && break; done
 for i in $(seq 1 60); do st=$(gh api $W/runs/$R --jq '.status+" "+(.conclusion//"")'); case "$st" in completed*) break;; esac; sleep 5; done
 X=$S/scrfk/$ST; rm -rf "$S/scrfk/$ST"; mkdir -p $X; git fetch -q origin +pricing-states:refs/remotes/origin/pricing-states; [ "$(git show origin/pricing-states:RUN_ID)" = "$R" ] || { echo "$ST: branch holds another run"; continue; }
 git archive origin/pricing-states | tar -x -C $X; echo "$ST inputs run $R $st"
done
python3.13 - <<'P'
import glob,re,csv,os
S='/tmp/claude-0/s/108683065754/scratchpad/scrfk/'; n=lambda s:re.sub('[^a-z0-9]','',s.lower()); L=[]; tot=0
for f in sorted(glob.glob(S+'*/**/entry_numbers.md',recursive=True)):
    mid=os.path.basename(os.path.dirname(f)); d=re.search(r'(\d{8})$',mid); 
    if not d: continue
    d=f'{d[1][:4]}-{d[1][4:6]}-{d[1][6:]}'; v=mid[:-9]; E={}
    for l in open(f):
        p=l.strip().split('|')
        if len(p)>=5 and p[0].isdigit(): E[(p[0],n(p[2]))]=p[4].strip()
    sh=glob.glob(f'data/*_bets/{d}-{v}-betmatic-preopen-ledger.csv')
    if not sh: print('no orders for',mid); continue
    R=list(csv.DictReader(open(sh[0]))); H={(x['race'],n(x['horse'])) for x in R}; gone=[k for k in H if E.get(k,'missing') not in('0','','False','false','no')]; tot+=len(H)
    print(mid,len(E),'runners;',len(H),'of ours;','scratched/missing:',[(k,E.get(k,'missing')) for k in sorted(gone)] or 'none')
P
