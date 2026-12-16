#!/bin/bash
# GITQ-1837 fallback supervisor: start the pusher loop if it is not running (heartbeat < 3 min = alive).
# systemd is NOT used: the service manager cannot reach GitHub without copying the egress proxy
# credentials into a unit/env file, which is forbidden. Run this from any agent turn (cron/hook/chat).
HID=~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq
P=~/workspace/section-zero/polish/plans/context/pusher.py
mkdir -p "$HID"
# REV-1143 L-567: expired waiting dl scan on every wake (gate only fired on commit-set; restart orphaned dl11:30 rows x3)
python3 -c "import sys; sys.path.insert(0,'$HOME/workspace/section-zero/polish/plans/context'); import claim_gate; e=claim_gate.gate_expired_handoff(); print('expired-handoff wake scan:', 'PASS' if not e else e)" 2>/dev/null || echo "expired-handoff wake scan: ERROR"
# GATE-COMM-MINTACKS-CONSUMER-1917 (58786): scheduled consumer for comm_audit
# --mint-acks (gate had no consumer; faults sat unacked). Stamp+flock throttled
# to 25 min inside comm_audit, so every wake may call it; minted ack rows are
# enqueued via jobcommit by the consumer itself.
timeout 120 python3 ~/workspace/section-zero/polish/plans/context/comm_audit.py --consume-mint-acks || echo "comm mint-acks consumer: ERROR $?"
# REV-1513 L-605: fix-in-file-not-in-process gate. A loop started before its script's
# mtime runs old code forever (stage_writer pid30684 started 13:26, put_back fix landed
# 15:01, fault stayed live). Restart stale loops between cycles on every wake.
restart_if_stale() { # pidfile script
  [ -f "$1" ] || return 0; _pid=$(cat "$1" 2>/dev/null); kill -0 "$_pid" 2>/dev/null || return 0
  _start=$(date -d "$(ps -o lstart= -p "$_pid" 2>/dev/null)" +%s 2>/dev/null) || return 0
  _mtime=$(stat -c %Y "$2" 2>/dev/null) || return 0
  if [ "$_mtime" -gt "$_start" ]; then echo "stale-code restart: $2 newer than pid $_pid, restarting"; kill "$_pid" 2>/dev/null; sleep 2; rm -f "$1"; fi
}
# FIX-2235: the ONE staging writer for muse/sz-next (lock-guarded: a second copy exits at once)
SW=~/workspace/goals/section-zero-polish-through-language-space/hidden_files/stage
mkdir -p "$SW"
restart_if_stale "$SW/writer.pid" ~/workspace/section-zero/polish/plans/context/stage_writer.py
if ! { [ -f "$SW/writer.pid" ] && kill -0 "$(cat "$SW/writer.pid")" 2>/dev/null; }; then
  GH_CALLER=stage-writer setsid nohup python3 ~/workspace/section-zero/polish/plans/context/stage_writer.py --loop 300 >> "$SW/writer.out" 2>&1 < /dev/null &
  echo $! > "$SW/writer.pid"; echo "stage writer started pid $!"
fi
restart_if_stale "$HID/pusher.pid" "$P"
# PUSHER-INCOMPLETEREAD-0405 (row 38284): pusher imports branchsync once; a
# branchsync-only fix never reaches the running loop unless it also restarts.
restart_if_stale "$HID/pusher.pid" ~/workspace/section-zero/polish/plans/context/branchsync.py
if [ -f "$HID/pusher.pid" ] && kill -0 "$(cat "$HID/pusher.pid")" 2>/dev/null; then
  age=$(( $(date +%s) - $(stat -c %Y "$HID/heartbeat" 2>/dev/null || echo 0) ))
  # paused cycles sleep up to 15 min, so a live pid with an old heartbeat is only stale past 20 min
  if [ "$age" -lt 1200 ]; then echo "pusher alive pid $(cat "$HID/pusher.pid") heartbeat ${age}s"; exit 0; fi
  kill "$(cat "$HID/pusher.pid")" 2>/dev/null; sleep 1
fi
[ -f "$HID/STOP" ] && { echo "pusher stopped by STOP file; not starting"; exit 0; }
GH_CALLER=pusher setsid nohup python3 "$P" --loop adaptive >> "$HID/pusher.out" 2>&1 < /dev/null &
sleep 3
echo "pusher started pid $(cat "$HID/pusher.pid" 2>/dev/null)"
