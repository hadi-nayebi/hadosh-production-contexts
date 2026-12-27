#!/bin/bash
# Step 2: proof f2894 (-t 1) + range 2885-2915 (-t 2) from Picture-03-Ravi-v5.blend, one lock hold.
# Exit 75 if slot busy (queue: Unit 4 render, then Unit 5 range, then this).
set -e
U=~/workspace/projects/section-zero-blender/unit3-ravi-v3; B=~/workspace/tools/blender-4.3.2/blender
S=$U/work/project/opening/Picture-03-Ravi-v5.blend
exec 9>/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
flock -w 60 9 || { echo "SLOT BUSY $(date +%T)"; exit 75; }
echo "LOCK $(date +%T)"; cd $U/work/project
rm -f $U/work/resume-cache/u3/p-v5-2894.mp4 $U/work/resume-cache/u3/range-v5.mp4
CACHE=$U/work/resume-cache LO=2894 HI=2894 OUT=p-v5-2894.mp4 $B --factory-startup -b -Y -t 1 $S --python-exit-code 1 -P opening/film.py > $U/v5/proofs/v5-2894.log 2>&1
ffmpeg -nostdin -v error -y -threads 1 -i $U/work/resume-cache/u3/p-v5-2894.mp4 -frames:v 1 $U/v5/proofs/v5-2894.png
rm -f $U/work/resume-cache/u3/p-v5-2894.mp4; echo "PROOF OK $(date +%T)"
CACHE=$U/work/resume-cache LO=2885 HI=2915 OUT=range-v5.mp4 $B --factory-startup -b -Y -t 2 $S --python-exit-code 1 -P opening/film.py > $U/v5/range.log 2>&1
cp $U/work/resume-cache/u3/range-v5.mp4 $U/v5/range-v5.mp4
echo "RANGE OK $(date +%T)"; ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $U/v5/range-v5.mp4
