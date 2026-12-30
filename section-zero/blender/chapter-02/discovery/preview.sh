set -eu
. ./env
# 5,531–8,320 inclusive, 93 seconds. Each film plays through the argument once.
ffmpeg -nostdin -v error -y -ss 184.333333333 -i Picture.mp4 -map 0:v -an -frames:v 2790 -c:v libx264 -threads 2 -preset veryfast -crf 14 -video_track_timescale 15360 -pix_fmt yuv420p -colorspace bt709 -color_trc bt709 -color_primaries bt709 extract.mp4
for k in A B; do
ffmpeg -nostdin -v error -y -i extract.mp4 -i r3/sound/Chapter-$k.flac -filter_complex '[1:a]atrim=start_sample=8848000:end_sample=13312000,asetpts=PTS-STARTPTS,afade=t=in:d=0.18,afade=t=out:st=92.82:d=0.18[a]' -map 0:v -map '[a]' -c:v copy -c:a aac -b:a 320k -movflags +faststart -movie_timescale 48000 -video_track_timescale 15360 delivery/From-Cabin-to-Concept-Space-$k.mp4
done
