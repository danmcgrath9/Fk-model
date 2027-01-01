#!/bin/bash
# scrdry.sh SHEET : DRY RUN of a sheet against BetMatic's own field (sends nothing). Prints horses BetMatic says are not running. For meetings Betwatch does not carry yet.
S=/tmp/claude-0/s/108683065754/scratchpad; W=repos/danmcgrath9/Fk-model/actions; F=$1
b=$(gh api "$W/workflows/fk-betmatic.yml/runs?per_page=1" --jq '.workflow_runs[0].id')
gh api -X POST $W/workflows/fk-betmatic.yml/dispatches -f ref=main -f 'inputs[action]=send' -f "inputs[file]=$F" -f 'inputs[unit]=50' -f 'inputs[when]=open' -f 'inputs[dry_run]=yes' >/dev/null || exit 1
for i in $(seq 1 12); do sleep 3; R=$(gh api "$W/workflows/fk-betmatic.yml/runs?per_page=1" --jq '.workflow_runs[0].id'); [ "$R" != "$b" ] && break; done
[ "$R" = "$b" ] && { echo "no run appeared"; exit 1; }
for i in $(seq 1 25); do st=$(gh api $W/runs/$R --jq '.status+" "+(.conclusion//"")'); case "$st" in completed*) break;; esac; sleep 3; done
J=$(gh api $W/runs/$R/jobs --jq '.jobs[0].id'); gh api $W/jobs/$J/logs 2>/dev/null | sed -E 's/^[0-9TZ:.-]+ //' > $S/scrdry.log
echo "run $R $st; would send $(grep -c 'DRY RUN, would send' $S/scrdry.log)"; grep -E "^SKIP|schedule on|Traceback|Error" $S/scrdry.log | grep -v "36;1m" | cut -c1-200
