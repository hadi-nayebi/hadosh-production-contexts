#!/bin/bash
# Unit 12 v2: one panel per Blender call through the canonical render queue (render_slot.sh); never batch, never drop a panel
cd "$(dirname "$0")"; mkdir -p render
for n in ${@:-$(seq 1 17)}; do
  [ -f render/p$(printf %02d $n).png ] && [ -z "$FORCE" ] && continue
  ~/workspace/section-zero/polish/tools/render_slot.sh timeout 2400 ~/workspace/tools/blender-4.2.23-linux-x64/blender -b --disable-autoexec --python scene_u12_v2.py -- shots_u12_v2.json render $n 2>&1 | grep -E "RENDERED|Error|Traceback|line [0-9]" >> render.log
done
echo ALLDONE >> render.log
