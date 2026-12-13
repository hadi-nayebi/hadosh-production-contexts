#!/bin/bash
# v6-fix renders: ONE panel per render_slot.sh hold (parent order 07:36: every Blender render through render_slot, cap 1).
# usage: run_slot.sh "4,17,..." <log>
cd "$(dirname "$0")"
SLOT=~/workspace/section-zero/polish/tools/render_slot.sh
for p in ${1//,/ }; do
  echo "== panel $p $(date -u +%T)" >> "$2"
  $SLOT ~/workspace/tools/blender-4.2.23-linux-x64/blender -b --disable-autoexec --python scene_u05_v4.py -- "$PWD/shots_u05_v4.json" "$PWD/render" "$p" >> "$2" 2>&1 < /dev/null
  echo "== done $p rc=$? $(date -u +%T)" >> "$2"
done
echo ALLDONE >> "$2"
