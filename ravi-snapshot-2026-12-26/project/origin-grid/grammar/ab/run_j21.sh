#!/bin/bash
# J21 A/B/C two-way clips at FINAL timing (J49: 149 f line slot, gaps 0.89-0.94 s; total 3236 f).
# timemap (u5-timemap-v7.json) -> build (fast bake) -> render 1440-2148 (709 f) -> mux A/B/C.
# One slot hold behind J42. Timeouts from measured rates:
#  timemap measured 75 s -> cap 900. Build visited 1259 f (B 276 + C1 620 + C2 365 - overlaps)
#  x 1.9 s/f x 1.5 = 3588 -> 3600. Render J01 measured 0.63 s/f; 709 x 0.63 x 1.5 = 670 -> cap 1500.
cd ~/workspace/projects/section-zero-blender
P=unit5-ravi-v2/project; B=~/workspace/tools/blender-4.3.2/blender; LOCK=$PWD/render-slot/blender.lock; G=origin-grid/grammar/ab
date -u +%FT%TZ > $G/j21-start.txt
flock -E 75 -w 3600 $LOCK bash -c '
  set -e
  cd ~/workspace/projects/section-zero-blender
  P=unit5-ravi-v2/project; B=~/workspace/tools/blender-4.3.2/blender; G=origin-grid/grammar/ab
  echo "SLOT ACQUIRED $(date -u +%FT%TZ)"
  timeout 900 $B -b $P/Direction-05-Ravi-v6.blend -t 2 --python-exit-code 1 -P origin-grid/grammar/u5_timemap.py -- origin-grid/grammar/u5-timemap-v7.json $P/Direction-05-AB-base149.blend $G/timemap149-report.json > $G/timemap149.log 2>&1 || { echo "timemap FAIL"; tail -5 $G/timemap149.log; exit 1; }
  grep TIMEMAP $G/timemap149.log
  timeout 3600 $B -b $P/Direction-05-AB-base149.blend -t 2 --python-exit-code 1 -P $G/ab_twoway.py -- $P/Direction-05-AB-twoway-proof.blend $G/build-log.json > $G/build.log 2>&1 || { echo "AB build FAIL"; grep -E "Error|Traceback" -A4 $G/build.log | tail -12; exit 1; }
  grep -E "G3 BUILD|REPORT" $G/build.log | cut -c1-900
  echo "BUILD DONE $(date -u +%FT%TZ)"
  cd $P
  SLOTS="1440 2148" CLIP=/home/hatch/workspace/projects/section-zero-blender/$G/picture.mp4 OPENBLAS_NUM_THREADS=2 timeout 1500 $B --factory-startup -b -t 2 -Y Direction-05-AB-twoway-proof.blend --python-exit-code 1 -P export.py > ../../$G/render.log 2>&1 || { echo "AB render FAIL"; tail -5 ../../$G/render.log; exit 1; }
  echo "RENDER DONE $(date -u +%FT%TZ)"
' || { echo "J21 slot/build/render FAIL rc=$?"; exit 1; }
for c in A B C; do ffmpeg -v error -y -i $G/picture.mp4 -i $G/ab-$c-mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -t 23.6333 $G/U5-two-way-AB-$c-PROOF.mp4; done
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $G/U5-two-way-AB-C-PROOF.mp4
date -u +%FT%TZ > $G/j21-end.txt; echo J21 DONE
