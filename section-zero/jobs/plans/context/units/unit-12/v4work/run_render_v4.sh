#!/bin/bash
# Unit 12 v4 P16 only (row 34606): one Blender call through render_slot.sh
cd "$(dirname "$0")"; mkdir -p render
~/workspace/section-zero/polish/tools/render_slot.sh timeout 2400 ~/workspace/tools/blender-4.2.23-linux-x64/blender -b --disable-autoexec --python scene_u12_v4.py -- shots_u12_v4.json render 16 2>&1 | grep -E "RENDERED|Error|Traceback|line [0-9]" >> render.log
echo ALLDONE >> render.log
