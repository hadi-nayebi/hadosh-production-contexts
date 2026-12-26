#!/bin/bash
# Unit 6 v3 full render + encode + verify (flicker fix; grid pass renders in the SAME run).
# usage: render_v3_full.sh [scene.blend] [out.mp4]
#   default scene: work/project/unit-06/Direction-06-Ravi-v3.blend   (pass the grid scene once it exists)
#   default out:   deliver/Unit-06-Ravi-v3.mp4
#   rehearsal:     SLOTS="1 3" render_v3_full.sh <scene> <scratch.mp4>   (renders 3 frames, skips length check)
# Why full, not ranges: 2,136 of 2,346 frames change (flicker/changed-ranges.json: 1-1448, 1481-1484,
# 1663-2346), and the origin grid touches every star frame, so a splice would replace ~91% anyway.
# Exit 75 = render slot busy (do other work, rerun; never wait-loop).
set -euo pipefail
D=/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2
P=$D/work/project/unit-06
B=/home/hatch/workspace/tools/blender-4.3.2/blender
SCENE=${1:-$P/Direction-06-Ravi-v3.blend}
OUT=${2:-$D/deliver/Unit-06-Ravi-v3.mp4}
SL=${SLOTS:-1 2346}
PIC=$D/flicker/render/picture-$(basename "$OUT" .mp4).mp4
mkdir -p $D/flicker/render
exec 9>/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
flock -w 60 9 || { echo "render slot busy"; exit 75; }
t0=$(date +%s)
cd $P
SLOTS="$SL" CLIP=$PIC OPENBLAS_NUM_THREADS=2 timeout 1800 $B --factory-startup -b -t 2 -Y "$SCENE" \
  --python-exit-code 1 -P $P/export.py 2>&1 | tee $D/flicker/render/render.log | grep -E "^video|Error" || true
t1=$(date +%s)
flock -u 9
# Encode: kit preset as v2 (CRF 15 medium yuv420p, AAC 256k 48 kHz, faststart), audio = the v2 mix, untouched.
A=(-i $D/work/audio/u6-v2-mix.wav)
[ "$SL" != "1 2346" ] && A=(-t 0.1 -i $D/work/audio/u6-v2-mix.wav)
nice ffmpeg -v error -y -i $PIC "${A[@]}" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$OUT"
t2=$(date +%s)
n=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$OUT")
echo "frames $n  render $((t1-t0)) s  encode $((t2-t1)) s  -> $OUT"
if [ "$SL" = "1 2346" ]; then
  [ "$n" = 2346 ] || { echo "FAIL frame count $n"; exit 1; }
  nice ffmpeg -nostats -i "$OUT" -af loudnorm=print_format=summary -f null - 2>&1 | grep -E "Input Integrated|Input True Peak"
  sha256sum "$OUT"
fi
