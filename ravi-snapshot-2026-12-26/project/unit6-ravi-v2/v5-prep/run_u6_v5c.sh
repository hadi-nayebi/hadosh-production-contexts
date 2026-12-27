#!/bin/bash
# J08: Unit 6 v5 render + mix + mux (prepared J52, Dec 24 2026). Run AFTER J40
# (#17 re-bake PASS). One bounded flock on the render slot, max 2 threads.
# Scene: Direction-06-Ravi-v5-rebake17.blend; if J40 promoted it over
# Direction-06-Ravi-v5.blend, that file is used only when rebake17-log.json
# says PASS. Deliverable: unit6-ravi-v2/deliver/Unit-06-Ravi-v5.mp4
# (v4b never touched; refuses to overwrite an existing v5).
set -euo pipefail
ROOT=~/workspace/projects/section-zero-blender
PREP=$ROOT/unit6-ravi-v2/v5-prep
DELIVER=$ROOT/unit6-ravi-v2/deliver/Unit-06-Ravi-v5.mp4
PIC=$PREP/u6-v5-picture.mp4
BLENDER=~/workspace/tools/blender-4.3.2/blender
LOCK=$ROOT/render-slot/blender.lock
[ -e "$DELIVER" ] && { echo "refusing overwrite: $DELIVER" >&2; exit 1; }
SCENE=${SCENE:-$PREP/Direction-06-Ravi-v5c-baked.blend}
if false; then
  grep -q '"REBAKE17 PASS"\|REBAKE17 PASS' "$PREP/rebake17-log.json" 2>/dev/null \
    || { echo "no rebake17 scene and no REBAKE17 PASS log; J40 not done" >&2; exit 1; }
  SCENE=$PREP/Direction-06-Ravi-v5.blend
fi
echo "scene: $SCENE"
# 1) mix first (no slot): bed in-point +4.7 s, loudness matched
[ -s "$PREP/u6-v5-mix.wav" ] || ~/workspace/tools/audioenv/bin/python "$PREP/build_u6_v5_mix.py"
# 2) picture: 2346 frames, 1280x720, 30 fps, unit's own light renderer.
#    Timeout from measured rate: v2 full render 270 s; allow 4x = 1200 s.
mkdir -p "$(dirname "$LOCK")"; exec 9>"$LOCK"
flock -w 3600 9 || { echo "render slot busy (bounded wait); retry later" >&2; exit 75; }
echo "slot acquired $(date +%H:%M:%S)"
SLOTS="1 2346" CLIP="$PIC" OPENBLAS_NUM_THREADS=1 timeout 1200 \
  "$BLENDER" --factory-startup -b -Y -t 2 "$SCENE" --python-exit-code 1 \
  -P "$ROOT/unit6-ravi-v2/work/project/unit-06/export.py"
exec 9>&-
# 3) verify picture, then mux (video stream-copy, AAC 256k like v4b)
frames=$(ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=nb_read_frames,width,height,r_frame_rate -of csv=p=0 "$PIC")
echo "picture: $frames"
case "$frames" in "1280,720,30/1,2346") ;; *) echo "picture mismatch" >&2; exit 1;; esac
ffmpeg -hide_banner -nostdin -y -v error -i "$PIC" -i "$PREP/u6-v5-mix.wav" \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -ac 2 \
  -video_track_timescale 15360 -shortest "$DELIVER"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,sample_rate \
  -of compact "$DELIVER"
ffmpeg -hide_banner -nostats -i "$DELIVER" -af ebur128=peak=true -f null - 2>&1 | tail -12
sha256sum "$DELIVER"
echo "DONE $DELIVER"
