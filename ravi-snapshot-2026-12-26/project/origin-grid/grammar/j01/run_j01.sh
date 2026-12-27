#!/bin/bash
# J01 look-back proof chain: timemap (G6 warp) -> grammar build -> ranged render -> proof-only audio mux.
# Render slot: flock -w 60 with -E 75; retries only while the slot is busy, at most 20 tries (20 min max wait).
cd ~/workspace/projects/section-zero-blender
G=origin-grid/grammar/j01; P=unit5-ravi-v2/project; B=~/workspace/tools/blender-4.3.2/blender; LOCK=$PWD/render-slot/blender.lock
slot(){ for i in $(seq 1 20); do flock -E 75 -w 60 $LOCK "$@"; rc=$?; [ $rc -eq 75 ] && { echo "slot busy try $i"; continue; }; return $rc; done; echo "slot never free (20 min)"; return 75; }
date -u +%FT%TZ > $G/start2.txt
slot timeout 900 $B -b $P/Direction-05-Ravi-v6.blend -t 2 --python-exit-code 1 -P origin-grid/grammar/u5_timemap.py -- origin-grid/grammar/j01-timemap.json $P/Direction-05-J01-base.blend $G/timemap-report.json > $G/timemap.log 2>&1 || { echo timemap FAIL; tail -5 $G/timemap.log; exit 1; }
grep TIMEMAP $G/timemap.log
export J01_T='{"common_in":2841,"common_out0":2958,"common_out1":3002,"dash_in0":2872,"dash_in1":2912,"curve_in0":2905,"curve_in1":2958,"dash_out0":2958,"dash_out1":3000,"local_in":2952,"local_leave":3210,"handback0":3050,"handback1":3082}'
slot timeout 1500 $B -b $P/Direction-05-J01-base.blend -t 2 --python-exit-code 1 -P origin-grid/grammar/j01_lookback.py -- $P/Direction-05-J01-lookback-proof.blend $G/build-log.json > $G/build.log 2>&1 || { echo build FAIL; grep -E "Error|Traceback" -A4 $G/build.log | tail -12; exit 1; }
grep -E "J01 BUILD|REPORT" $G/build.log | cut -c1-900
cd $P
SLOTS="2820 3105" CLIP=/home/hatch/workspace/projects/section-zero-blender/$G/picture.mp4 OPENBLAS_NUM_THREADS=2 slot timeout 1500 $B --factory-startup -b -t 2 -Y Direction-05-J01-lookback-proof.blend --python-exit-code 1 -P export.py > ../../$G/render.log 2>&1 || { echo render FAIL; tail -5 ../../$G/render.log; exit 1; }
cd ../..
python3 $G/proof_audio.py $G/proof-audio.f32 && ffmpeg -v error -y -i $G/picture.mp4 -f f32le -ar 48000 -ac 2 -i $G/proof-audio.f32 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest $G/U5-lookback-proof-J01.mp4
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $G/U5-lookback-proof-J01.mp4
date -u +%FT%TZ > $G/end.txt; echo DONE
