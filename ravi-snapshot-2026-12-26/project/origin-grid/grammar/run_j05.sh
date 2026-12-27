#!/bin/bash
# J05 Unit 5 v7 picture (Dec 24 2026). Slot order: J21, J40, then J05.
# Waits for J40 rebake17 PASS (60 s checks, 60 min max), then one bounded flock per Blender step.
cd ~/workspace/projects/section-zero-blender || exit 1
G=origin-grid/grammar; P=unit5-ravi-v2/project; B=~/workspace/tools/blender-4.3.2/blender
LOCK=$PWD/render-slot/blender.lock
slot(){ flock -E 75 -w 3600 $LOCK "$@"; }
log(){ echo "[$(date -u +%FT%TZ)] $*"; }
log "J05 start, waiting for J40 rebake17 PASS"
for i in $(seq 1 60); do
  if python3 -c "
import json,sys
try: d=json.load(open('unit6-ravi-v2/v5-prep/rebake17-log.json'))
except Exception: sys.exit(1)
s=json.dumps(d).upper()
sys.exit(0 if 'PASS' in s and 'FAIL' not in s.replace('FAILURES','') else 1)
" 2>/dev/null; then log "J40 PASS found"; break; fi
  if [ "$i" = 60 ]; then log "J40 PASS not seen in 60 min - stopping"; exit 2; fi
  sleep 60
done
log "timemap v6 -> v7 base 3236f"
slot timeout 1800 $B -b $P/Direction-05-Ravi-v6.blend -t 2 --python-exit-code 1 \
  -P $G/u5_timemap.py -- $G/u5-timemap-v7.json $P/Direction-05-Ravi-v7-base3236.blend $G/u5-timemap-v7-report.json \
  > $G/j05-timemap.log 2>&1 || { log "timemap FAIL"; tail -15 $G/j05-timemap.log; exit 1; }
tail -3 $G/j05-timemap.log
log "g3 build (fast bake, 2.11 s/computed-frame measured J42)"
slot timeout 4000 env BAKE_S_PER_FRAME=2.11 BAKE_FRAMES=1150 \
  $B -b $P/Direction-05-Ravi-v7-base3236.blend -t 2 --python-exit-code 1 \
  -P $G/g3_build_u5v7.py -- $P/Direction-05-Ravi-v7.blend $G/g3-build-v7-log.json \
  > $G/j05-build.log 2>&1 || { log "build FAIL"; grep -E "Error|Traceback" -A4 $G/j05-build.log | tail -15; exit 1; }
grep -E "BAKE_TIMEOUT|B040|LANDED|G3 BUILD" $G/j05-build.log
log "render 1-3236"
(cd $P && SLOTS="1 3236" CLIP=/home/hatch/workspace/projects/section-zero-blender/$G/u5v7-picture.mp4 \
  OPENBLAS_NUM_THREADS=2 slot timeout 3600 $B --factory-startup -b -t 2 -Y Direction-05-Ravi-v7.blend \
  --python-exit-code 1 -P export.py > ../../$G/j05-render.log 2>&1) || { log "render FAIL"; tail -5 $G/j05-render.log; exit 1; }
tail -3 $G/j05-render.log
log "assemble picture-only (placeholder silence, audio is J03)"
ffmpeg -v error -y -i $G/u5v7-picture.mp4 -f lavfi -i anullsrc=channel_layout=stereo:sample_rate=48000 \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest unit5-ravi-v2/deliver/Unit-05-Ravi-v7-picture-only.mp4
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames,width,height,r_frame_rate \
  -of default=noprint_wrappers=1 unit5-ravi-v2/deliver/Unit-05-Ravi-v7-picture-only.mp4
log "J05 DONE"
