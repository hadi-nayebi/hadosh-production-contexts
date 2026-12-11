#!/bin/bash
# GITQ-1837 fallback supervisor: start the pusher loop if it is not running (heartbeat < 3 min = alive).
# systemd is NOT used: the service manager cannot reach GitHub without copying the egress proxy
# credentials into a unit/env file, which is forbidden. Run this from any agent turn (cron/hook/chat).
HID=~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq
P=~/workspace/section-zero/polish/plans/context/pusher.py
mkdir -p "$HID"
if [ -f "$HID/pusher.pid" ] && kill -0 "$(cat "$HID/pusher.pid")" 2>/dev/null; then
  age=$(( $(date +%s) - $(stat -c %Y "$HID/heartbeat" 2>/dev/null || echo 0) ))
  # paused cycles sleep up to 15 min, so a live pid with an old heartbeat is only stale past 20 min
  if [ "$age" -lt 1200 ]; then echo "pusher alive pid $(cat "$HID/pusher.pid") heartbeat ${age}s"; exit 0; fi
  kill "$(cat "$HID/pusher.pid")" 2>/dev/null; sleep 1
fi
[ -f "$HID/STOP" ] && { echo "pusher stopped by STOP file; not starting"; exit 0; }
GH_CALLER=pusher setsid nohup python3 "$P" --loop 60 >> "$HID/pusher.out" 2>&1 < /dev/null &
sleep 3
echo "pusher started pid $(cat "$HID/pusher.pid" 2>/dev/null)"
