#!/bin/bash
# One slot hold: v3 -> v3b (kit factors, head key values only), dump v3b heads, proof frame f403. Exit 75 if slot busy.
D=/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2
P=$D/work/project/unit-06
B=/home/hatch/workspace/tools/blender-4.3.2/blender
exec 9>/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
flock -w 60 9 || { echo "slot busy"; exit 75; }
set -e
OPENBLAS_NUM_THREADS=1 timeout 600 $B --factory-startup -b -t 1 $P/Direction-06-Ravi-v3.blend --python-exit-code 1 -P $D/flicker/v3b/apply_v3b.py -- $P/Direction-06-Ravi-v3b.blend $D/flicker/v3b/apply_v3b.json 2>&1 | grep -E "APPLIED|Error|assert|Traceback" || true
test -f $P/Direction-06-Ravi-v3b.blend
OPENBLAS_NUM_THREADS=1 timeout 900 $B --factory-startup -b -t 1 $P/Direction-06-Ravi-v3b.blend --python-exit-code 1 -P $D/flicker/dump_heads.py -- $D/flicker/v3b/heads-v3b.json 2>&1 | tail -2
OPENBLAS_NUM_THREADS=1 timeout 600 $B --factory-startup -b -t 1 -Y $P/Direction-06-Ravi-v3b.blend --python-exit-code 1 -P $D/scripts/render_frames.py -- $D/flicker/v3b/proof 403 895 2>&1 | tail -2
