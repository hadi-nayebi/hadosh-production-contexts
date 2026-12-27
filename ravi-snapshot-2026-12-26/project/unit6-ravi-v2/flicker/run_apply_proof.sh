#!/bin/bash
# One slot hold: v2 -> v3 scene (head key values only), then v3 proof frames. Exit 75 if slot busy.
D=/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2
P=$D/work/project/unit-06
B=/home/hatch/workspace/tools/blender-4.3.2/blender
exec 9>/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
flock -w 60 9 || { echo "slot busy"; exit 75; }
set -e
OPENBLAS_NUM_THREADS=1 timeout 600 $B --factory-startup -b -t 1 $P/Direction-06-Ravi-v2.blend --python-exit-code 1 -P $D/flicker/apply_v3.py -- $P/Direction-06-Ravi-v3.blend $D/flicker/apply_v3.json 2>&1 | grep -E "APPLIED|Error|assert" || true
test -f $P/Direction-06-Ravi-v3.blend
OPENBLAS_NUM_THREADS=1 timeout 600 $B --factory-startup -b -t 1 -Y $P/Direction-06-Ravi-v3.blend --python-exit-code 1 -P $D/scripts/render_frames.py -- $D/flicker/proof-v3 $(seq 395 455) 826 1310 1395 1900 2150 2>&1 | tail -2
