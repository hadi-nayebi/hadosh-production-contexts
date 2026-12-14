#!/bin/bash
cd "$(dirname "$0")"
SLOT=~/workspace/section-zero/polish/tools/render_slot.sh
for p in ${1//,/ }; do
  echo "== panel $p $(date -u +%T)" >> "$2"
  $SLOT ~/workspace/tools/blender-4.2.23-linux-x64/blender -b --disable-autoexec --python scene_u05_v6b.py -- "$PWD/shots_u05_v6b.json" "$PWD/render" "$p" >> "$2" 2>&1 < /dev/null
  echo "== done $p rc=$? $(date -u +%T)" >> "$2"
done
echo ALLDONE >> "$2"
