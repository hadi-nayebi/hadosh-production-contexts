#!/bin/bash
cd "$(dirname "$0")"
for n in "$@"; do
  ( HOLD_MAX=1800 bash ~/workspace/section-zero/polish/tools/render_slot.sh ~/workspace/tools/blender-4.2.23-linux-x64/blender -b --disable-autoexec --python scene_u11_v2.py -- shots_u11_v2.json render $n >> render_v2_$n.log 2>&1; echo "panel $n rc $?" >> render_v2_done.log ) &
done
wait
echo ALLDONE >> render_v2_done.log
