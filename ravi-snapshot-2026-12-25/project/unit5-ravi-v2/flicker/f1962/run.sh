#!/bin/bash
# One slot hold: f1962 fix on v4 (in place, backup f1962/Direction-05-Ravi-v4-pre1962.blend), re-dump heads, proof frames 1960-1964.
U=/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2; B=/home/hatch/workspace/tools/blender-4.3.2/blender
exec 9>/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
flock -w 60 9 || { echo "slot busy"; exit 75; }
set -e
OPENBLAS_NUM_THREADS=1 timeout 600 $B --factory-startup -b -t 1 $U/flicker/f1962/Direction-05-Ravi-v4-pre1962.blend --python-exit-code 1 -P $U/flicker/f1962/fix.py -- $U/project/Direction-05-Ravi-v4.blend $U/flicker/f1962/fix.json 2>&1 | grep -E "FIXED|Error|assert"
OPENBLAS_NUM_THREADS=1 timeout 600 $B --factory-startup -b -t 1 $U/project/Direction-05-Ravi-v4.blend --python-exit-code 1 -P $U/flicker/f1962/probe.py 2>&1 | grep -E "SPIKES|Error"
OPENBLAS_NUM_THREADS=1 timeout 600 $B --factory-startup -b -t 1 -Y $U/project/Direction-05-Ravi-v4.blend --python-exit-code 1 -P $U/flicker/render_frames.py -- $U/flicker/f1962/after 1960 1961 1962 1963 1964 2>&1 | grep -E "RENDERED|Error"
