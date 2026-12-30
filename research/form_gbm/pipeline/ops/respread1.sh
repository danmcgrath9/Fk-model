#!/bin/bash
# respread1.sh PREFIX K DIR : cancel K-cancel.csv, send K.csv, put the new ledger rows back in the meeting's ledger, confirm pending
cd /home/user/fk-model; S=/tmp/claude-0/s/108683065754/scratchpad; P=$1; K=data/state_bets/$2; D=$3
sync(){ for i in 1 2 3 4; do git fetch -q origin main; git rebase -q --autostash origin/main; git push -q origin HEAD:main 2>/dev/null && return; sleep 2; done; echo PUSH FAILED; }
F="

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01EWqEfn1skQfDPb65tQpKTS"
sync; $S/bm2.sh cancel $K-cancel.csv 30 >/dev/null; echo "cancelled $(grep -cE '^[0-9]+ 200' $S/bm2_last.log) of $(($(wc -l < $K-cancel.csv)-1))"
$S/bm2.sh send $K.csv 60 | grep -E "ALREADY|STUCK"; grep -oE "sent: [0-9]+" $S/bm2_last.log | head -1; sync
[ -f $K-ledger.csv ] && tail -n +2 $K-ledger.csv >> $D/$P-betmatic-preopen-ledger.csv && git add -A && git commit -qm "$P: race re-priced after a scratching, new orders on$F"; sync
$S/bm2.sh pending $K-ledger.csv 20 | tail -1
