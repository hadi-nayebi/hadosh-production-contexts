#!/bin/bash
# restart shared warm review server. Run it OUTSIDE render_slot (J0081): a server started inside a render_slot hold used to
# inherit the lock fd and block every heavy render for as long as it lived. review.py serve now refuses to start if it
# sees an inherited render lock, and this script closes fd 8/9 for the server just in case.
# Before killing the old server it waits (up to 120 s each) until neither render lock is held, so no job loses the server
# mid-render. It only PROBES the locks (flock -n ... true releases at once); it never holds them while the server runs.
set -e
P=~/workspace/section-zero/polish/plans
cd ~/workspace/section-zero/polish/pipeline/wt
for L in render.fast.lock render.lock; do
  for i in $(seq 1 240); do flock -n "$P/$L" true && break; sleep 0.5; done
done
OLD=$(python3 -c "import json;print(json.load(open('/tmp/muse-review-server.json'))['pid'])" 2>/dev/null || true)
[ -n "$OLD" ] && kill "$OLD" 2>/dev/null || true
for i in $(seq 1 30); do [ -n "$OLD" ] && kill -0 "$OLD" 2>/dev/null && sleep 1 || break; done
: > /tmp/review-serve.log
setsid nohup ~/workspace/tools/venv-capture/bin/python system/capture/review.py serve >> /tmp/review-serve.log 2>&1 8>&- 9>&- </dev/null &
for i in $(seq 1 90); do grep -q -E "ready on port|REFUSED" /tmp/review-serve.log && break; sleep 1; done
cat /tmp/review-serve.log; cat /tmp/muse-review-server.json
