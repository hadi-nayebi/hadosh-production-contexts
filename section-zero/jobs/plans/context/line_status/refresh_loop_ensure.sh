#!/bin/bash
# refresh_loop_ensure.sh — self-recovery for the line-status refresh loop.
# Root cause it closes: refresh_loop.sh was a bare nohup process; the
# ~2026-12-19 23:10 EST VM restart killed it and nothing restarted it
# (heartbeat rule only detected). Supervision now, in order:
#   1. systemd unit sz-refresh-loop.service (Restart=always,
#      WantedBy=default.target — the target this guest actually reaches)
#      supervises the loop process.
#   2. This script, polled by the runtime-managed hook
#      sz-refresh-loop-watchdog (survives VM replacement, unlike /etc),
#      reinstalls the unit from the canonical copy if missing, restarts
#      a hung loop (pid alive, heartbeat > MAX_AGE), and falls back to a
#      detached start if systemd is unavailable.
# flock in refresh_loop.sh remains the singleton guard: a duplicate
# starter exits 0 and changes nothing.
# Exit 0 = healthy or recovered; 1 = could not recover (hook wakes main).
# Env overrides exist for the planted test only.
set -u
HIDDEN="${SZ_HIDDEN:-$HOME/workspace/goals/section-zero-polish-through-language-space/hidden_files}"
ASSETS="$HIDDEN/assets_line"
HEARTBEAT="$ASSETS/refresh_loop.heartbeat"
PIDFILE="$ASSETS/refresh_loop.pid"
LOOP_CMD="${SZ_LOOP_CMD:-bash $ASSETS/refresh_loop.sh}"
MAX_AGE="${SZ_HEARTBEAT_MAX:-600}"
UNIT_NAME="sz-refresh-loop.service"
UNIT_CANONICAL="${SZ_UNIT_CANONICAL:-$ASSETS/$UNIT_NAME}"
UNIT_INSTALLED="${SZ_UNIT_INSTALLED:-/etc/systemd/system/$UNIT_NAME}"
LOG="$ASSETS/refresh_loop_ensure.log"

log() { echo "$(date -Is) $*" >>"$LOG" 2>/dev/null; echo "$*"; }

pid_alive() {
  local pid=""
  [ -f "$PIDFILE" ] && pid="$(cat "$PIDFILE" 2>/dev/null)"
  [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null && echo "$pid"
}

heartbeat_age() {
  [ -f "$HEARTBEAT" ] || { echo 999999; return; }
  echo $(( $(date +%s) - $(stat -c %Y "$HEARTBEAT") ))
}

systemd_ok() {
  [ "${SZ_NO_SYSTEMD:-0}" = "1" ] && return 1
  command -v systemctl >/dev/null 2>&1 && systemctl is-system-running >/dev/null 2>&1
}

install_unit() {
  # Reinstall after VM replacement wiped /etc. Canonical copy is in home.
  [ -f "$UNIT_CANONICAL" ] || return 1
  if ! cmp -s "$UNIT_CANONICAL" "$UNIT_INSTALLED" 2>/dev/null; then
    cp "$UNIT_CANONICAL" "$UNIT_INSTALLED" || return 1
    systemctl daemon-reload || return 1
    log "installed $UNIT_NAME from canonical copy"
  fi
  systemctl enable "$UNIT_NAME" >/dev/null 2>&1 || true
}

start_loop() {
  if systemd_ok && install_unit; then
    systemctl start "$UNIT_NAME" && { log "started via systemd"; return 0; }
    log "systemctl start failed; falling back to detached start"
  fi
  # --fork: without it the loop stays our child and bash waits on it at
  # exit (planted test hung exactly there).
  ( cd "$HIDDEN" && setsid --fork nohup $LOOP_CMD >>"$ASSETS/refresh_loop.out" 2>&1 < /dev/null )
  log "started detached: $LOOP_CMD"
}

PID="$(pid_alive || true)"
AGE="$(heartbeat_age)"

if [ -n "$PID" ] && [ "$AGE" -le "$MAX_AGE" ]; then
  # Healthy. Still make sure the unit exists so the NEXT boot/replacement
  # is covered even if this instance was started by hand.
  if systemd_ok && [ ! -f "$UNIT_INSTALLED" ]; then install_unit || true; fi
  echo "healthy pid=$PID heartbeat_age=${AGE}s"
  exit 0
fi

if [ -n "$PID" ]; then
  log "hung loop pid=$PID heartbeat_age=${AGE}s > ${MAX_AGE}s; restarting"
  if systemd_ok && systemctl is-active --quiet "$UNIT_NAME" 2>/dev/null; then
    systemctl restart "$UNIT_NAME" && { log "restarted via systemd"; exit 0; }
  fi
  kill "$PID" 2>/dev/null
  for _ in 1 2 3 4 5; do kill -0 "$PID" 2>/dev/null || break; sleep 1; done
  kill -9 "$PID" 2>/dev/null || true
else
  log "loop not running (heartbeat_age=${AGE}s); starting"
fi

start_loop

# Verify a live pid appears (loop writes pidfile before first cycle).
for _ in $(seq 1 15); do
  sleep 1
  NEW_PID="$(pid_alive || true)"
  if [ -n "$NEW_PID" ] && [ "$NEW_PID" != "$PID" ]; then
    log "recovered pid=$NEW_PID"
    echo "recovered pid=$NEW_PID"
    exit 0
  fi
done
log "FAILED to recover refresh loop"
echo "FAILED to recover refresh loop" >&2
exit 1
