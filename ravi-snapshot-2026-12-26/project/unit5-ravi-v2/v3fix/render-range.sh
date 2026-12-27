#!/bin/bash
# Unit 5 v3 range render: only frames where boat tags are visible (409-539).
# Alpha is 0 at <=408 and at 540, so seams are untouched frames.
set -euo pipefail
cd /home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2
date +%H:%M:%S
CLIP=v3fix/segment-409-539.mp4 SLOTS="409 539" \
  flock -w 60 /home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock \
  ~/workspace/tools/blender-4.3.2/blender -b -t 2 -Y project/Direction-05-Ravi-v3.blend -P project/export.py
date +%H:%M:%S
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames,width,height -of csv v3fix/segment-409-539.mp4
