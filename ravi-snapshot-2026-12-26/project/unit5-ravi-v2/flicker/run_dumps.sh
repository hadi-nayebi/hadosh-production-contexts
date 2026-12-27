#!/bin/bash
# One slot hold: dump v3 heads, then pre-arrows + arrow standard WITHOUT separation (in memory only). Exit 75 if busy.
U=/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2
B=/home/hatch/workspace/tools/blender-4.3.2/blender
exec 9>/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
flock -w 60 9 || { echo "slot busy"; exit 75; }
set -e
OPENBLAS_NUM_THREADS=1 timeout 900 $B --factory-startup -b -t 1 $U/project/Direction-05-Ravi-v3.blend --python-exit-code 1 -P $U/flicker/dump_heads.py -- $U/flicker/heads-v3.json 2>&1 | grep -E "DUMPED|Error" 
OPENBLAS_NUM_THREADS=1 timeout 900 $B --factory-startup -b -t 1 $U/project/Direction-05-Ravi-v2-pre-arrows.blend --python-exit-code 1 -P $U/flicker/dump_heads.py -- $U/flicker/heads-nosep.json nosep 2>&1 | grep -E "DUMPED|ARROW|Error"
