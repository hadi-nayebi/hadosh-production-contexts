#!/bin/bash
# v8: the heavy queue waits ~20-25 min per ticket, so one ticket per panel would take ~8 h for 22 panels.
# Still ONE render at a time through render_slot.sh, but each hold renders a group of panels in one Blender process.
# usage: run_slot_groups.sh "8,9,12,13" "16,19,24,17" ... -- <log>
cd "$(dirname "$0")"
LOG="${@: -1}"; SLOT=~/workspace/section-zero/polish/tools/render_slot.sh
for g in "${@:1:$#-1}"; do
  echo "== group $g $(date -u +%T)" >> "$LOG"
  $SLOT ~/workspace/tools/blender-4.2.23-linux-x64/blender -b --disable-autoexec --python scene_u05_v4.py -- "$PWD/shots_u05_v4.json" "$PWD/render" "$g" >> "$LOG" 2>&1 < /dev/null
  echo "== done group $g rc=$? $(date -u +%T)" >> "$LOG"
done
echo ALLDONE >> "$LOG"
