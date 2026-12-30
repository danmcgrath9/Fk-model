#!/bin/bash
# lowswap.sh PREFIX...: swap a closed meeting's orders to the 5% lower minimums. One BetMatic job at a time.
cd /home/user/fk-model; S=/tmp/claude-0/s/108683065754/scratchpad; T(){ TZ=Australia/Melbourne date +%T; }
put(){ git add -A data; git commit -qm "$1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01EWqEfn1skQfDPb65tQpKTS"; for i in 1 2 3 4; do git fetch -q origin main; git rebase -q --autostash origin/main; git push -q origin HEAD:main 2>/dev/null && return; sleep 3; done; echo "PUSH FAILED"; }
wait_bm(){ while pgrep -f "bm2.s[h]" >/dev/null; do sleep 1; done; }
for P in "$@"; do
  D=data/state_bets; [ -f data/live_bets/$P-betmatic-preopen.csv ] && D=data/live_bets; SH=$D/$P-betmatic-preopen.csv; LG=$D/$P-betmatic-preopen-ledger.csv
  C=$(python3.13 - $SH <<'PY'
import sys,csv,os,re,time
S='/tmp/claude-0/s/108683065754/scratchpad/'; norm=lambda s:re.sub('[^a-z0-9]','',s.lower())
ALIAS=eval(re.search(r'^ALIAS = (\{.*\})',open(S+'openwatch.py').read(),re.M)[1])
r=next(csv.DictReader(open(sys.argv[1]))); fs=[f for f in (S+'bw-watch-all.md',S+'bw-watch-prev.md') if os.path.exists(f) and 'CSV-END' in open(f).read()]
f=max(fs,key=os.path.getmtime); age=time.time()-os.path.getmtime(f); op=set()
for x in csv.DictReader(open(f).read().split('CSV-BEGIN')[-1].split('CSV-END')[0].strip().splitlines()):
    tf=(x.get('tab_first') or '').split(':')[0]
    if tf and float(tf)>1.01 and x['date']==r['date'] and norm(r['venue']) in (norm(x['track']),ALIAS.get(norm(x['track']))): op.add(x['race'])
print('OPEN '+','.join(sorted(op)) if op else 'OLD PULL %d min'%(age/60) if age>900 else 'CLOSED')
PY
)
  [ "$C" = CLOSED ] || { echo "$(T) SKIPPED $P: $C"; continue; }
  wait_bm; git fetch -q origin main; git rebase -q --autostash origin/main
  n=$(python3.13 -c "import csv;print(sum(len([i for i in r['notification_ids'].replace(',',' ').replace(';',' ').split()]) for r in csv.DictReader(open('$LG'))))")
  git mv $LG $D/$P-low5-cancel.csv; cp $S/low5/$P-new.csv $SH; put "$P: every minimum 5% lower (founder, 31 Dec), orders being swapped"
  echo "$(T) $P cancelling $n"; $S/bm2.sh cancel $D/$P-low5-cancel.csv 60 >/dev/null
  ok=$(grep -cE '^[0-9]+ 200' $S/bm2_last.log); echo "$(T) $P cancelled $ok of $n"; cp $S/bm2_last.log $S/low5/$P-cancel.log
  grep -q "notifications to cancel" $S/bm2_last.log || { echo "STOPPED at $P: CANCEL DID NOT RUN"; exit 1; }
  for t in 1 2; do $S/bm2.sh send $SH 110 | grep -E "ALREADY OPEN|STUCK"; cp $S/bm2_last.log $S/low5/$P-send.log; grep -qE "sent: [0-9]+" $S/bm2_last.log && break; echo "send unclear, once more"; done
  git fetch -q origin main; git rebase -q --autostash origin/main
  echo "$(T) $P $(grep -oE 'sent: [0-9]+[^;]*' $S/bm2_last.log | head -1 | cut -c1-90); fails $(grep -c '^FAIL' $S/bm2_last.log); ledger $(($(wc -l < $LG 2>/dev/null || echo 1)-1)) of $(($(wc -l < $SH)-1))"
done; echo "LOWSWAP DONE $(T)"
