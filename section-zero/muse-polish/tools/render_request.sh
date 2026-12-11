#!/bin/bash
# render_request.sh JOB [--lane fast|heavy] [--cwd DIR] -- CMD ARGS...   (P100)
# Queue a render for the async runner (tools/render_runner.py) instead of waiting in render_slot yourself.
# Prints the request id. Then: sz_job.py job pause JOB --wait render --resume "<next step>" and END the worker.
# The runner marks JOB ready in JOBS.md when all its requests are done; logs: plans/render_requests/logs/<id>.log,
# results: plans/render_requests/done/<id>.json (rc). A --only list longer than 20 frames is split into ≤20-frame holds.
set -e
Q=${RENDER_REQ_DIR:-$HOME/workspace/section-zero/polish/plans/render_requests}
JOB=$1; shift; LANE=heavy; CWD=$PWD
while [ $# -gt 0 ]; do case $1 in --lane) LANE=$2; shift 2;; --cwd) CWD=$2; shift 2;; --) shift; break;; *) break;; esac; done
[ -n "$JOB" ] && [ $# -gt 0 ] || { echo "usage: render_request.sh JOB [--lane fast|heavy] [--cwd DIR] -- CMD..." >&2; exit 2; }
mkdir -p "$Q/pending"
ID=$(TZ=America/New_York date +%Y%m%d-%H%M%S)-$JOB-$$
python3 - "$Q/pending/$ID.json" "$JOB" "$LANE" "$CWD" "$@" <<'PY'
import json, sys, datetime, zoneinfo
f, job, lane, cwd, *cmd = sys.argv[1:]
t = datetime.datetime.now(zoneinfo.ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M:%S')
json.dump({'job': job, 'lane': lane, 'cwd': cwd, 'cmd': cmd, 'queued': t}, open(f + '.tmp', 'w'))
import os; os.rename(f + '.tmp', f)
PY
# P133: start the runner (and warm server) if they are down — after a VM restart nobody else does (J0192 waited on a
# dead runner 06:51–06:53). Pid-reuse safe (checks the command line, not just the pid).
SVC="$(dirname "$(readlink -f "$0")")/render_services.sh"; [ -f "$SVC" ] || SVC=$HOME/workspace/section-zero/polish/tools/render_services.sh
if [ -f "$SVC" ]; then RENDER_REQ_DIR=$Q bash "$SVC" ensure
else P=$(cat "$Q/runner.pid" 2>/dev/null || true)
  { [ -n "$P" ] && kill -0 "$P" 2>/dev/null; } || echo "render_request: WARNING runner not running and render_services.sh missing: python3 tools/render_runner.py start" >&2
fi
echo "$ID"
