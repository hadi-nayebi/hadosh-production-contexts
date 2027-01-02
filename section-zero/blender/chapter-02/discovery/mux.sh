set -eu
mkdir -p delivery
for k in A B; do
 ffmpeg -nostdin -v error -n -i Picture.mp4 -i "r3/sound/Chapter-$k.flac" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -movie_timescale 48000 -video_track_timescale 15360 -avoid_negative_ts disabled -movflags +faststart "delivery/Direction-Chapter-02-R3$k.mp4"
done
