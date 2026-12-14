#!/bin/bash
# Unit 12 v3 chunk A (row 30512): one panel per Blender call through render_slot.sh; order P13 P2 P4 P11 P12 P17
cd "$(dirname "$0")"; mkdir -p render
for n in ${@:-13 2 4 11 12 17}; do
  ~/workspace/section-zero/polish/tools/render_slot.sh timeout 2400 ~/workspace/tools/blender-4.2.23-linux-x64/blender -b --disable-autoexec --python scene_u12_v3.py -- shots_u12_v3.json render $n 2>&1 | grep -E "RENDERED|Error|Traceback|line [0-9]" >> render.log
done
echo ALLDONE >> render.log
