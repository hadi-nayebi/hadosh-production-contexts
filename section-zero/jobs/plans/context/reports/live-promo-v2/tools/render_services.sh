#!/bin/bash
# render_services.sh [ensure|status]  (P133) — make sure the async render runner and the warm review server are running.
# A VM replacement (06:36 EST 2026-12-11) restarts nothing: the runner's pid file survived but pointed at a dead (or
# reused) pid, and /tmp lost the warm server's port file, so frame jobs waited on a dead runner or rendered cold.
# render_request.sh and render_slot.sh call `ensure` first, so the first render after a restart brings both back.
#   - runner: alive = pid in plans/render_requests/runner.pid exists AND its cmdline is render_runner.py (pid reuse safe);
#     else `render_runner.py start` (daemonizes, returns in ~1 s).
#   - warm server: alive = pid in the port file exists AND its cmdline is review.py serve; else it is started detached
#     (setsid, fds 8/9 closed, never inside a render-slot hold: callers run ensure BEFORE taking a ticket). Ensure does
#     NOT wait for it to be ready (~15–30 s): that call renders cold, the next ones use it. The port is whatever the
#     server picks and writes to the port file; nothing here assumes a fixed port.
# One starter at a time (flock -n on plans/render_services.lock); a second caller skips. Restarts are logged to
# plans/render_services.log. RENDER_ENSURE=0 disables it (tests / when Ravi restarts by hand).
# Overrides (tests): SZ_POLISH, RENDER_REQ_DIR, MUSE_REVIEW_PORTFILE, RENDER_RUNNER_START, WARM_START, WARM_PATTERN.
POL=${SZ_POLISH:-$HOME/workspace/section-zero/polish}
Q=${RENDER_REQ_DIR:-$POL/plans/render_requests}
PF=${MUSE_REVIEW_PORTFILE:-/tmp/muse-review-server.json}
PFF=${MUSE_REVIEW_FAST_PORTFILE:-/tmp/muse-review-fast.json}   # LIVE-PROMO-PREP-V2: the fast lane has its own warm server
LOG=$POL/plans/render_services.log
RUNNER_START=${RENDER_RUNNER_START:-"python3 $POL/tools/render_runner.py start"}
# LIVE-PROMO-PREP-V2 (2026-12-13): warm servers run tools/review_serve.py (per-job player, abandoned jobs dropped, one
# server per lane) on pipeline/wt's review.py helpers. WARM_START gets the port file and lane name appended. The literal
# "review.py serve" stays in the command line: the ~20 worktree mirrors (work/*/tools/render_services.sh, old full
# copies) look for that string and otherwise start a legacy server over the port file (09:19 EST 2026-12-13).
WARM_START=${WARM_START:-"cd $POL/pipeline/wt && exec $HOME/workspace/tools/venv-capture/bin/python $POL/tools/review_serve.py system/capture/review.py serve"}
est() { TZ=America/New_York date '+%Y-%m-%d %H:%M:%S'; }
pid_is() {   # pid_is PID PATTERN : process exists and its command line matches PATTERN
  [ -n "$1" ] && [ -r "/proc/$1/cmdline" ] && tr '\0' ' ' < "/proc/$1/cmdline" | grep -q -- "$2"
}
runner_ok() { pid_is "$(cat "$Q/runner.pid" 2>/dev/null)" 'render_runner.py'; }
warm_pid() { python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['pid'])" "${1:-$PF}" 2>/dev/null; }
warm_ok() { pid_is "$(warm_pid "${1:-$PF}")" "${WARM_PATTERN:-review_serve.py}"; }
warm_starting() {   # a server for this port file exists but has not written it yet: don't start a second one
  pgrep -f -- "${WARM_PATTERN:-review_serve.py}.*--portfile ${1:-$PF}" >/dev/null 2>&1
}

case ${1:-ensure} in
  status)
    runner_ok && r="running $(cat "$Q/runner.pid")" || r=down
    warm_ok "$PF" && w="running $(warm_pid "$PF") $(python3 -c "import json,sys;print('port',json.load(open(sys.argv[1]))['port'])" "$PF" 2>/dev/null)" || w=down
    warm_ok "$PFF" && wf="running $(warm_pid "$PFF")" || wf=down
    echo "runner: $r | warm server (heavy): $w | warm server (fast): $wf"; { runner_ok && warm_ok "$PF" && warm_ok "$PFF"; } ;;
  ensure)
    [ "${RENDER_ENSURE:-1}" = 0 ] && exit 0
    runner_ok && warm_ok "$PF" && warm_ok "$PFF" && exit 0                       # fast path: two /proc reads + one tiny python
    mkdir -p "$(dirname "$LOG")" "$Q"
    exec 7>>"$POL/plans/render_services.lock"
    flock -n 7 || exit 0                                 # someone else is starting them right now
    if ! runner_ok; then
      out=$(bash -c "$RUNNER_START" 7>&- 8>&- 9>&- </dev/null 2>&1 | tail -1)
      echo "$(est) | runner was down -> started: $out | by pid $PPID" >> "$LOG"
      echo "render_services: render runner was not running — started it ($out)" >&2
    fi
    for lp in "heavy:$PF" "fast:$PFF"; do
      ln=${lp%%:*}; pf=${lp#*:}
      if ! warm_ok "$pf" && ! warm_starting "$pf"; then
        setsid nohup bash -c "$WARM_START --portfile $pf --name $ln" >> /tmp/review-serve-$ln.log 2>&1 7>&- 8>&- 9>&- </dev/null &
        echo "$(est) | warm server [$ln] was down -> starting pid $! (port written to $pf when ready) | by pid $PPID" >> "$LOG"
        echo "render_services: warm review server [$ln] was not running — starting it (this render may run cold)" >&2
      fi
    done
    exit 0 ;;
  *) echo "usage: render_services.sh [ensure|status]" >&2; exit 2 ;;
esac
