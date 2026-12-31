#!/bin/bash
set -euo pipefail
p=out6/Direction-Chapter-02
if [ "${1:-}" = sound ];then
 ffmpeg -y -v error -threads 1 -i final6/sound/Chapter.flac -map_metadata -1 -metadata title="Direction • Chapter 2 • Concept Space • R6" -metadata artist="Hadosh Academy" -c:a libmp3lame -b:a 192k "$p-R6-Listen.mp3"
 ffmpeg -v error -xerror -i "$p-R6-Listen.mp3" -f null -
else
 ffmpeg -y -v error -threads 2 -ss 161 -i "$p-Concept-Space-R6.mp4" -t 115 -map_metadata -1 -metadata title="Direction • From house to brick house" -metadata artist="Hadosh Academy" -c:v libx264 -preset veryfast -crf 15 -threads 3 -c:a aac -b:a 256k -movflags +faststart "$p-R6-Brick.mp4"
 ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames "$p-R6-Brick.mp4"
fi
