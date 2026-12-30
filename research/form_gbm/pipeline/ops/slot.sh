#!/bin/bash
# slot.sh CMD...: run a BetMatic read between two lowswap meetings (pauses lowswap, my own script, right after a meeting is on)
S=/tmp/claude-0/s/108683065754/scratchpad; PID=$(pgrep -f "bash $S/lowswap.s[h]" | head -1)
if [ -n "$PID" ]; then n=$(grep -c "sent:" $S/lowswap2.log); until [ "$(grep -c 'sent:' $S/lowswap2.log)" -gt $n ] || ! kill -0 $PID 2>/dev/null; do sleep 0.3; done; kill -STOP $PID; fi
"$@"; [ -n "$PID" ] && kill -CONT $PID; echo "slot done $(TZ=Australia/Melbourne date +%T)"
