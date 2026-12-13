#!/bin/bash
# Unit 14 v2: one Blender call per panel through render_slot.sh (never batch, never drop)
cd "$(dirname "$0")"; mkdir -p render; RS=~/workspace/section-zero/polish/tools/render_slot.sh; BL=~/workspace/tools/blender-4.2.23-linux-x64/blender
for n in 03 04 13; do [ -f render/tray_p$n.png ] || $RS timeout 2400 $BL -b --disable-autoexec --python scene_u14_tray_v2.py -- $PWD/render/tray_p$n.png $PWD/tray_p$n.json 2>&1 | grep -E "RENDERED|Error|Traceback" >> render.log; done
for n in 5 6; do [ -f render/p0$n.png ] || $RS timeout 2400 $BL -b --disable-autoexec --python scene_u14_v2.py -- shots_u14_v2.json render $n 2>&1 | grep -E "RENDERED|Error|Traceback|line [0-9]" >> render.log; done
echo ALLDONE >> render.log
