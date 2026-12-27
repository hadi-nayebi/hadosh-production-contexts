#!/bin/bash
# Mux picture-v7.mp4 with A/B/C mixes -> deliver/Unit-05-Ravi-v7-{A,B,C}.mp4, verify.
set -euo pipefail
U=/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2
PIC=$U/project/u5-w1/picture-v7.mp4
for V in A B C; do
  OUT=$U/deliver/Unit-05-Ravi-v7-$V.mp4
  [ -e "$OUT" ] && { echo "refusing overwrite $OUT"; exit 1; }
  nice ffmpeg -v error -y -i "$PIC" -i "$U/work/audio/u5-v7$V-mix.wav" \
    -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest \
    -movflags +faststart "$OUT"
  echo "muxed $OUT"
done
for V in A B C; do
  OUT=$U/deliver/Unit-05-Ravi-v7-$V.mp4
  ffprobe -v error -count_frames -select_streams v:0 \
    -show_entries stream=width,height,r_frame_rate,nb_read_frames -of csv=p=0 "$OUT"
  ffmpeg -v error -i "$OUT" -map 0:v -f framemd5 - | md5sum
  nice ffmpeg -nostats -i "$OUT" -af loudnorm=print_format=summary -f null - 2>&1 \
    | grep -E "Input Integrated|Input True Peak"
  sha256sum "$OUT"
done
# reuse-range proof: decoded frames f1-9, f41-184 vs v6
for R in "0 9" "40 144"; do set -- $R
  a=$(ffmpeg -v error -i "$PIC" -vf "select='between(n\,$1\,$2)',setpts=N" -fps_mode passthrough -f framemd5 - | md5sum)
  b=$(ffmpeg -v error -i "$U/deliver/Unit-05-Ravi-v6.mp4" -vf "select='between(n\,$1\,$2)',setpts=N" -fps_mode passthrough -f framemd5 - | md5sum)
  echo "frames $1-$2 new=$a v6=$b"
done
