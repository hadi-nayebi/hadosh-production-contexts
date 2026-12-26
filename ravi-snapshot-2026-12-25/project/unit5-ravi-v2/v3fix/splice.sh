#!/bin/bash
# Unit 5 v3 splice: v2 frames 1-408 + new 409-539 + v2 540-3095, audio stream-copied from v2.
set -euo pipefail
cd /home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2
date +%H:%M:%S
ffmpeg -nostdin -y -v error -stats \
  -i deliver/Unit-05-Ravi-v2.mp4 \
  -i v3fix/segment-409-539.mp4 \
  -i deliver/Unit-05-Ravi-v2.mp4 \
  -filter_complex "[0:v]trim=end_frame=408,setpts=PTS-STARTPTS,setsar=0[a];[1:v]setpts=PTS-STARTPTS,setsar=0[b];[2:v]trim=start_frame=539,setpts=PTS-STARTPTS,setsar=0[c];[a][b][c]concat=n=3:v=1:a=0[v]" \
  -map "[v]" -map 0:a -c:v libx264 -preset fast -crf 15 -threads 2 -pix_fmt yuv420p \
  -video_track_timescale 15360 -c:a copy -movflags +faststart \
  deliver/Unit-05-Ravi-v3.mp4
date +%H:%M:%S
ls -la deliver/Unit-05-Ravi-v3.mp4
