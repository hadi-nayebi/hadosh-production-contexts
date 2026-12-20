#!/bin/bash
# Line-status refresher (backstop; owners rewrite on change — ASSET_BRIEF.md,
# pdf_line/BUILDER_BRIEF.md, review_line/REVIEWER_BRIEF.md). Root cause of
# 2026-12-19 staleness: the old loop was finite (80 x ~3 min) and died
# silently; pdf_line had no refresher at all. 2026-12-19 23:37: review_line
# STATUS 134 min stale — it was the one line this loop did not refresh, and
# the loop itself died in the ~23:10 VM restart (heartbeat 23:09 EST, pid
# gone). Now: indefinite, singleton via flock, heartbeat file, all three
# lines every cycle. If heartbeat >10 min old, restart and name it.
# 2026-12-20: supervised by systemd sz-refresh-loop.service (Restart=always,
# WantedBy=default.target) + hook watchdog refresh_loop_ensure.sh; absolute
# cd because systemd's HOME is not /home/hatch (first start exited 1 on ~).
cd /home/hatch/workspace/goals/section-zero-polish-through-language-space/hidden_files || exit 1
exec 9>assets_line/.refresh_loop.lock
flock -n 9 || { echo "refresh_loop already running"; exit 0; }
echo $$ > assets_line/refresh_loop.pid
while true; do
  TZ=America/New_York timeout 120 python3 assets_line/status_update.py >/dev/null 2>>assets_line/status_update.err
  TZ=America/New_York timeout 120 python3 pdf_line/status_update.py >/dev/null 2>>pdf_line/status_update.err
  TZ=America/New_York timeout 180 python3 review_line/review_status.py >/dev/null 2>>review_line/status_update.err
  timeout 200 python3 assets_line/reuse_audit.py >/dev/null 2>>assets_line/status_update.err
  timeout 200 python3 assets_line/adopt_sweep.py >/dev/null 2>>assets_line/status_update.err
  date -Is > assets_line/refresh_loop.heartbeat
  sleep 180
done
