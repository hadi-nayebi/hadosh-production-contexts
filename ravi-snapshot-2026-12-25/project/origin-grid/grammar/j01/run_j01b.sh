#!/bin/bash
# J01b: landed-map grid matched to Unit 6 #14 (J07 14:00, u6-frame-in-u5.json, floor 0.108) + common grid
# dissolves before it goes edge-on (2920-2960). One bounded flock wait per step (dashboard 13:14).
cd ~/workspace/projects/section-zero-blender
G=origin-grid/grammar/j01; P=unit5-ravi-v2/project; B=~/workspace/tools/blender-4.3.2/blender; LOCK=$PWD/render-slot/blender.lock
slot(){ flock -E 75 -w 3600 $LOCK "$@"; }
date -u +%FT%TZ > $G/start-b.txt
export J01_MAP=$PWD/unit6-ravi-v2/v5-prep/u6-frame-in-u5.json J01_MAP_FLOOR=0.108
export J01_T='{"common_in":2841,"common_out0":2920,"common_out1":2960,"dash_in0":2872,"dash_in1":2912,"curve_in0":2905,"curve_in1":2958,"dash_out0":2958,"dash_out1":3000,"local_in":2952,"local_leave":3210,"handback0":3050,"handback1":3082}'
slot timeout 1500 $B -b $P/Direction-05-J01-base.blend -t 2 --python-exit-code 1 -P origin-grid/grammar/j01_lookback.py -- $P/Direction-05-J01b-lookback-proof.blend $G/build-log-b.json > $G/build-b.log 2>&1 || { echo build FAIL; grep -E "Error|Traceback" -A4 $G/build-b.log | tail -12; exit 1; }
grep -E "J01 BUILD|REPORT" $G/build-b.log | cut -c1-1200
date -u +%FT%TZ > $G/build-b-end.txt
(cd $P && SLOTS="2820 3105" CLIP=/home/hatch/workspace/projects/section-zero-blender/$G/picture-b.mp4 OPENBLAS_NUM_THREADS=2 slot timeout 1500 $B --factory-startup -b -t 2 -Y Direction-05-J01b-lookback-proof.blend --python-exit-code 1 -P export.py > ../../$G/render-b.log 2>&1) || { echo render FAIL; tail -5 $G/render-b.log; exit 1; }
ffmpeg -v error -y -i $G/picture-b.mp4 -f f32le -ar 48000 -ac 2 -i $G/proof-audio.f32 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest $G/U5-lookback-proof-J01b.mp4
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $G/U5-lookback-proof-J01b.mp4
date -u +%FT%TZ > $G/end-b.txt; echo J01b DONE
