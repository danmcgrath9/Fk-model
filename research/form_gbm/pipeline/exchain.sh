#!/bin/bash
# exchain.sh: run fk-experiment calls one at a time. Lines of "script|args|outfile" on stdin.
S=$(cd "$(dirname "$0")" && pwd)
while IFS='|' read -r sc ar out; do
  [ -z "$sc" ] && continue
  c=$(curl -s -o /dev/null -w "%{http_code}" -X POST -H "Accept: application/vnd.github+json" -H "Content-Type: application/json" "https://api.github.com/repos/danmcgrath9/Fk-model/actions/workflows/fk-experiment.yml/dispatches" -d "{\"ref\":\"main\",\"inputs\":{\"script\":\"$sc\",\"args\":\"$ar\"}}")
  r=$(bash $S/waitexp.sh "$out" | head -1); echo "$sc $ar -> $c $r"
done
