#!/bin/bash
# one panel per render_slot hold (parent order 07:36: every Blender render through tools/render_slot.sh, one at a time; never launch blender directly)
cd "$(dirname "$0")"
for n in "$@"; do
  HOLD_MAX=900 bash ~/workspace/section-zero/polish/tools/render_slot.sh ~/workspace/tools/blender-4.2.23-linux-x64/blender -b --disable-autoexec --python scene_u11_v1.py -- shots_u11_v1.json render $n >> render.log 2>&1
done
echo ALLDONE >> render.log
