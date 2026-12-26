#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
filter='scale=iw:ih:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p'
case "${1:-clean}" in
  clean) output=Direction-01-02-Clean.mp4 ;;
  review) output=Direction-01-02-Magenta.mp4; filter+=',ass=review.ass' ;;
  *) echo 'Use clean or review' >&2; exit 1 ;;
esac
for unit in 1 2; do
  total=1356; if [[ $unit == 2 ]]; then total=2748; fi
  for ((i=1; i<=total; i+=3)); do
    printf -v picture "frames/%s/%06d.png" "$unit" "$i"
    [[ -s "$picture" ]] || { echo "Missing $picture" >&2; exit 1; }
  done
done
[[ $(find frames/1 frames/2 -name '*.png' -type f | wc -l) == 1368 ]]
ffmpeg -nostdin -loglevel error -xerror -framerate 10 -pattern_type glob -i 'frames/[12]/*.png' -i opening/Opening.m4a -map 0:v:0 -map 1:a:0 -vf "$filter,fps=30" -c:v libx264 -threads 6 -preset veryfast -crf 15 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:a copy -movflags +faststart -y "$output"
[[ $(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$output") == 4104 ]]
[[ $(ffmpeg -v error -i "$output" -map 0:a:0 -c copy -f hash -hash sha256 -) == SHA256=179430f547ca741bca1a76e74f9c3e2e778dffb898b8d3a1414bb2a87ad7eb3f ]]
