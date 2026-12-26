#!/bin/bash
# Step 3: splice range into a copy of v4 (kit preset CRF 15 medium), audio stream-copied from v4.
set -e
U=~/workspace/projects/section-zero-blender/unit3-ravi-v3; D=$U/deliver
ffmpeg -nostdin -v error -y -threads 2 -i $D/Unit-03-Ravi-v4.mp4 -i $U/v5/range-v5.mp4 -filter_complex \
"[0:v]trim=end_frame=2884,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[0:v]trim=start_frame=2915,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[v]" \
-map "[v]" -map 0:a -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -r 30 -c:a copy -movflags +faststart $D/Unit-03-Ravi-v5.mp4
echo "SPLICED $(date +%T)"
