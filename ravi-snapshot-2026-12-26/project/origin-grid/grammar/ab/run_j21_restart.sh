#!/bin/bash
# J21 restart 15:15 EST after J57 grid stability fix. Base149 timemap already done (kept).
# Timeouts from measured rates x1.5: local 205 computed x1.64=336s; common ~788 est computed
# x1.12=883s; bake ~1219s + load/dashes/save ~120s -> x1.5 = ~2000 -> cap 2100.
# Render 709 f x 0.63 s/f (J01 measured) x1.5 = 670 -> cap 1000.
set -u
cd ~/workspace/projects/section-zero-blender
P=unit5-ravi-v2/project; B=~/workspace/tools/blender-4.3.2/blender; LOCK=$PWD/render-slot/blender.lock; G=origin-grid/grammar/ab
date -u +%FT%TZ > $G/j21-restart-start.txt
flock -E 75 -w 3600 $LOCK bash -c '
  set -e
  cd ~/workspace/projects/section-zero-blender
  P=unit5-ravi-v2/project; B=~/workspace/tools/blender-4.3.2/blender; G=origin-grid/grammar/ab
  echo "SLOT ACQUIRED $(date -u +%FT%TZ)"
  timeout 2100 $B -b $P/Direction-05-AB-base149.blend -t 2 --python-exit-code 1 -P $G/ab_twoway.py -- $P/Direction-05-AB-twoway-proof.blend $G/build-log.json > $G/build.log 2>&1 || { echo "AB build FAIL rc=$?"; grep -E "Error|Traceback|Assertion|GRID STABILITY|B ORIGIN" -A4 $G/build.log | tail -20; exit 1; }
  grep -E "GRID STABILITY|B ORIGIN|G3 BUILD|REPORT" $G/build.log | cut -c1-900
  echo "BUILD DONE $(date -u +%FT%TZ)"
  cd $P
  SLOTS="1440 2148" CLIP=/home/hatch/workspace/projects/section-zero-blender/$G/picture.mp4 OPENBLAS_NUM_THREADS=2 timeout 1000 $B --factory-startup -b -t 2 -Y Direction-05-AB-twoway-proof.blend --python-exit-code 1 -P export.py > ../../$G/render.log 2>&1 || { echo "AB render FAIL rc=$?"; tail -5 ../../$G/render.log; exit 1; }
  echo "RENDER DONE $(date -u +%FT%TZ)"
' || { echo "J21 restart slot/build/render FAIL rc=$?"; exit 1; }
for c in A B C; do ffmpeg -v error -y -i $G/picture.mp4 -i $G/ab-$c-mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -t 23.6333 $G/U5-two-way-AB-$c-PROOF.mp4 || exit 1; done
for c in A B C; do echo -n "$c "; ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames,width,height,r_frame_rate -show_entries format=duration -of default=nw=1 $G/U5-two-way-AB-$c-PROOF.mp4; done
date -u +%FT%TZ > $G/j21-restart-end.txt; echo J21 RESTART DONE
