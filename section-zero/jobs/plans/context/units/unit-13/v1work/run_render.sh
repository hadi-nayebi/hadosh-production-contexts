#!/bin/bash
# Unit 13 v1: one panel per Blender call, every call through the VM render queue (render_slot.sh, parent order 07:36 EST)
cd "$(dirname "$0")"; mkdir -p render
for n in ${@:-$(seq 1 18)}; do
  RENDER_LANE=heavy ~/workspace/section-zero/polish/tools/render_slot.sh ~/workspace/tools/blender-4.2.23-linux-x64/blender -b --disable-autoexec --python scene_u13_v1.py -- shots_u13_v1.json render $n 2>&1 | grep -E "RENDERED|Error|Traceback" >> render.log
done
echo ALLDONE >> render.log
