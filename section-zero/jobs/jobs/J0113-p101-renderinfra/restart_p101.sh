#!/bin/bash
# restart shared warm server from a given checkout (default pipeline/wt) — outside render_slot, same rules as J0067 restart.sh
set -e
P=~/workspace/section-zero/polish/plans; DIR=${1:-~/workspace/section-zero/polish/pipeline/wt}
cd "$DIR"
for L in render.fast.lock render.lock; do for i in $(seq 1 240); do flock -n "$P/$L" true && break; sleep 0.5; done; done
OLD=$(python3 -c "import json;print(json.load(open('/tmp/muse-review-server.json'))['pid'])" 2>/dev/null || true)
[ -n "$OLD" ] && kill "$OLD" 2>/dev/null || true
for i in $(seq 1 30); do [ -n "$OLD" ] && kill -0 "$OLD" 2>/dev/null && sleep 1 || break; done
: > /tmp/review-serve.log
setsid nohup ~/workspace/tools/venv-capture/bin/python system/capture/review.py serve >> /tmp/review-serve.log 2>&1 8>&- 9>&- </dev/null &
for i in $(seq 1 90); do grep -q -E "ready on port|REFUSED" /tmp/review-serve.log && break; sleep 1; done
cat /tmp/review-serve.log; cat /tmp/muse-review-server.json
