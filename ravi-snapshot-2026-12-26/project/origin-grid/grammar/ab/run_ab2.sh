#!/bin/bash
# A/B two-way proof only (J01 already done). One bounded flock wait per step (dashboard 13:14: no re-queue retries).
cd ~/workspace/projects/section-zero-blender
P=unit5-ravi-v2/project; B=~/workspace/tools/blender-4.3.2/blender; LOCK=$PWD/render-slot/blender.lock; G=origin-grid/grammar/ab
slot(){ flock -E 75 -w 3600 $LOCK "$@"; }
date -u +%FT%TZ > $G/start.txt
slot timeout 900 $B -b $P/Direction-05-Ravi-v6.blend -t 2 --python-exit-code 1 -P origin-grid/grammar/u5_timemap.py -- $G/ab-timemap.json $P/Direction-05-AB-base.blend $G/timemap-report.json > $G/timemap.log 2>&1 || { echo "AB timemap FAIL"; tail -5 $G/timemap.log; exit 1; }
grep TIMEMAP $G/timemap.log
slot timeout 1500 $B -b $P/Direction-05-AB-base.blend -t 2 --python-exit-code 1 -P $G/ab_twoway.py -- $P/Direction-05-AB-twoway-proof.blend $G/build-log.json > $G/build.log 2>&1 || { echo "AB build FAIL"; grep -E "Error|Traceback" -A4 $G/build.log | tail -12; exit 1; }
grep -E "G3 BUILD|REPORT" $G/build.log | cut -c1-900
(cd $P && SLOTS="1440 2150" CLIP=/home/hatch/workspace/projects/section-zero-blender/$G/picture.mp4 OPENBLAS_NUM_THREADS=2 slot timeout 1500 $B --factory-startup -b -t 2 -Y Direction-05-AB-twoway-proof.blend --python-exit-code 1 -P export.py > ../../$G/render.log 2>&1) || { echo "AB render FAIL"; tail -5 $G/render.log; exit 1; }
for c in A B C; do ffmpeg -v error -y -i $G/picture.mp4 -i $G/ab-$c-mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest $G/U5-two-way-AB-$c-PROOF.mp4; done
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $G/U5-two-way-AB-C-PROOF.mp4
date -u +%FT%TZ > $G/end.txt; echo AB DONE
