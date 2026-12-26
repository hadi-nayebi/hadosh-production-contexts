#!/bin/bash
# Unit 5 v4 full render + encode + verify (arrowhead flicker fix; the origin grid is added to this same scene
# and renders in the SAME run). Route = v2's: project/export.py, audio = work/audio/u5-v2-mix.wav untouched.
# usage: render_v4_full.sh [scene.blend] [out.mp4]
#   default scene: project/Direction-05-Ravi-v4.blend   (pass the grid scene once it exists)
#   default out:   deliver/Unit-05-Ravi-v4.mp4
#   rehearsal:     SLOTS="1 3" render_v4_full.sh <scene> <scratch.mp4>   (3 frames, skips length/loudness check)
# Exit 75 = render slot busy (do other work, rerun; never wait-loop).
set -euo pipefail
U=/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2
P=$U/project
B=/home/hatch/workspace/tools/blender-4.3.2/blender
SCENE=${1:-$P/Direction-05-Ravi-v4.blend}
OUT=${2:-$U/deliver/Unit-05-Ravi-v4.mp4}
SL=${SLOTS:-1 3095}
PIC=$U/flicker/render/picture-$(basename "$OUT" .mp4).mp4
mkdir -p $U/flicker/render
exec 9>/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
flock -w 60 9 || { echo "render slot busy"; exit 75; }
t0=$(date +%s)
cd $P
SLOTS="$SL" CLIP=$PIC OPENBLAS_NUM_THREADS=2 timeout 2400 $B --factory-startup -b -t 2 -Y "$SCENE" \
  --python-exit-code 1 -P $P/export.py 2>&1 | tee $U/flicker/render/render.log | grep -E "^video|Error" || true
t1=$(date +%s)
flock -u 9
test -s "$PIC"
# Mux: picture stream copied as rendered by export.py (H.264 CRF 15 yuv420p, no second encode), audio = the v2 mix as AAC 256k 48 kHz, faststart.
A=(-i $U/work/audio/u5-v2-mix.wav)
[ "$SL" != "1 3095" ] && A=(-t 0.1 -i $U/work/audio/u5-v2-mix.wav)
nice ffmpeg -v error -y -i $PIC "${A[@]}" -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$OUT"
t2=$(date +%s)
n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$OUT")
echo "frames $n  render $((t1-t0)) s  encode $((t2-t1)) s  -> $OUT"
if [ "$SL" = "1 3095" ]; then
  [ "$n" = 3095 ] || { echo "FAIL frame count $n"; exit 1; }
  nice ffmpeg -nostats -i "$OUT" -af loudnorm=print_format=summary -f null - 2>&1 | grep -E "Input Integrated|Input True Peak"
  sha256sum "$OUT"
fi
