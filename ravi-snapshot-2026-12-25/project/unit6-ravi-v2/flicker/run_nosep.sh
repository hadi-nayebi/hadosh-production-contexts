#!/bin/bash
D=/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2
B=/home/hatch/workspace/tools/blender-4.3.2/blender
exec 9>/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
flock -w 60 9 || { echo "slot busy"; exit 75; }
OPENBLAS_NUM_THREADS=1 timeout 900 $B --factory-startup -b -t 1 $D/flicker/replay/base-copy.blend --python-exit-code 1 -P $D/flicker/replay/replay_dump.py -- $D/flicker/heads-nosep.json > $D/flicker/nosep.log 2>&1
echo "EXIT $?" >> $D/flicker/nosep.log
