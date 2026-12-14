#!/bin/bash
# v5 renders: ONE panel per render_slot.sh hold, sequential (CPU shared with the audio-first live build: no parallel renders).
# usage: run_slot.sh "12,13,..." <log>
cd "$(dirname "$0")"
SLOT=~/workspace/section-zero/polish/tools/render_slot.sh
for p in ${1//,/ }; do
  echo "== panel $p $(date -u +%T)" >> "$2"
  $SLOT ~/workspace/tools/blender-4.2.23-linux-x64/blender -b --disable-autoexec --python scene_u05_v5.py -- "$PWD/shots_u05_v5.json" "$PWD/render" "$p" >> "$2" 2>&1 < /dev/null
  echo "== done $p rc=$? $(date -u +%T)" >> "$2"
done
echo ALLDONE >> "$2"
