#!/bin/bash
cd /home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/v5-prep
L=atomic/logs/U6final-b11.log
echo "QUEUE_AT $(date +%T)" > $L
flock -E 75 -w 3600 /home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock bash -c '
echo "SLOT_AT $(date +%T)"; B_SAVE=$PWD/Direction-06-Ravi-v5c-edits.blend ~/workspace/tools/blender-4.3.2/blender -b Direction-06-Ravi-v5-s3-b13.blend -t 2 --python-exit-code 1 --python atomic/b11_drum_world.py; echo "RC $? END_AT $(date +%T)"' >> $L 2>&1
echo "FLOCK_RC $?" >> $L
