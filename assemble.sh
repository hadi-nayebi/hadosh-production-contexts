#!/bin/bash
# join segments (stream copy) and mux the master audio (video copied)
cd /home/claude/work/final; ls s??.mp4 | sort | sed "s/^/file '/;s/$/'/" > list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy video.mp4 && \
ffmpeg -y -loglevel error -i video.mp4 -i /home/claude/work/audio/master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest "$1" && ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"
