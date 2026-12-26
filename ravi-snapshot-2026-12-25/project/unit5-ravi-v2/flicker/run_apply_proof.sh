#!/bin/bash
# One slot hold: Unit 5 v3 -> v4 scene (head location/scale key VALUES only), dump v4 heads, then proof frames. Exit 75 if slot busy.
U=/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2
B=/home/hatch/workspace/tools/blender-4.3.2/blender
exec 9>/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
flock -w 60 9 || { echo "slot busy"; exit 75; }
set -e
OPENBLAS_NUM_THREADS=1 timeout 600 $B --factory-startup -b -t 1 $U/project/Direction-05-Ravi-v3.blend --python-exit-code 1 -P $U/flicker/apply_v4.py -- $U/project/Direction-05-Ravi-v4.blend $U/flicker/apply_v4.json 2>&1 | grep -E "APPLIED|Error|assert" || true
test -f $U/project/Direction-05-Ravi-v4.blend
OPENBLAS_NUM_THREADS=1 timeout 900 $B --factory-startup -b -t 1 $U/project/Direction-05-Ravi-v4.blend --python-exit-code 1 -P $U/flicker/dump_heads.py -- $U/flicker/heads-v4.json 2>&1 | grep -E "DUMPED|Error"
OPENBLAS_NUM_THREADS=1 timeout 600 $B --factory-startup -b -t 1 -Y $U/project/Direction-05-Ravi-v4.blend --python-exit-code 1 -P $U/flicker/render_frames.py -- $U/flicker/proof-v4 ${PROOF_FRAMES:-950 1100} 2>&1 | grep -E "RENDERED|Error"
