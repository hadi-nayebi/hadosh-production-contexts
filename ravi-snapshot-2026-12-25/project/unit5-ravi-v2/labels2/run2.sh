#!/bin/bash
set -e
cd ~/workspace/projects/section-zero-blender/unit5-ravi-v2
labels2/run.sh
S=$(date +%s)
SLOTS="1640 1735" CLIP=/tmp/u5-bend-pic.mp4 ~/workspace/tools/blender-4.3.2/blender -b -t 1 project/Direction-05-Ravi-v2-labels2.blend --python-exit-code 1 -P project/export.py > labels2/bend.out 2>&1
echo bend render $(( $(date +%s)-S ))s
