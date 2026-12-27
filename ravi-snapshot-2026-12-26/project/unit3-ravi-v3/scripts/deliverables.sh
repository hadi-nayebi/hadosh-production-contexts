#!/bin/bash
# deliverables.sh: encode v3 with delivered v2 audio (kit preset), contact strip, stills. Run after render.
set -e
U=~/workspace/projects/section-zero-blender/unit3-ravi-v3
PIC=$U/work/unit3-v3-picture.mp4
V2=~/workspace/projects/section-zero-blender/unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4
OUT=$U/deliver/Unit-03-Ravi-v3.mp4
mkdir -p $U/deliver
echo "picture: $(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames,width,height,r_frame_rate -of csv=p=0 $PIC)"
ffmpeg -nostdin -v error -y -i $PIC -i $V2 -map 0:v -map 1:a \
  -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -r 30 -threads 2 \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart $OUT
echo "delivered: $(ffprobe -v error -count_frames -show_entries stream=codec_type,nb_read_frames -show_entries format=duration -of default=nw=1 $OUT)"
# stills from the delivered movie (exact frames): 1:51 = 3331, clean tray = 2680
ffmpeg -nostdin -v error -y -i $OUT -vf "select='eq(n\,3330)'" -fps_mode passthrough -frames:v 1 $U/deliver/Unit-03-Ravi-v3-frame-3331-1m51.png
ffmpeg -nostdin -v error -y -i $OUT -vf "select='eq(n\,2679)'" -fps_mode passthrough -frames:v 1 $U/deliver/Unit-03-Ravi-v3-tray-still-frame-2680.png
# phone-size (400 px) contact strip of every arrow/label moment + 1:51
FR="400 540 1249 1509 1720 2000 2680 2903 3331 3800 3934 4050"
IN=""; FC=""; i=0
for f in $FR; do
  t=$(python3 -c "print(($f-1)/30)")
  IN="$IN -ss $t -i $OUT"
  FC="$FC[$i:v]scale=400:225,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='f$f':x=6:y=6:fontsize=20:fontcolor=white:borderw=2[v$i];"
  i=$((i+1))
done
FC="${FC}[v0][v1][v2]hstack=3[r0];[v3][v4][v5]hstack=3[r1];[v6][v7][v8]hstack=3[r2];[v9][v10][v11]hstack=3[r3];[r0][r1][r2][r3]vstack=4"
ffmpeg -nostdin -v error -y $IN -filter_complex "$FC" -frames:v 1 $U/deliver/Unit-03-Ravi-v3-phone-strip.png
chmod 664 $U/deliver/*
ls -la $U/deliver/