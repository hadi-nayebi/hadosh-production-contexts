#!/bin/sh
# Run from the chapter root with the path to the viewing film and a fresh receipt filename.
set -eu
test ! -e "$2"
ffmpeg -nostdin -v warning -xerror -stats_period 10 -progress "$2" -readrate 1 -threads 2 -i "$1" \
 -filter_complex_threads 1 -filter_complex '[0:v]split=2[a][b];[b]scale=480:270:flags=lanczos[phone];[0:a]atrim=end_sample=18572800,ebur128=peak=true:metadata=1[sound]' \
 -map '[a]' -map '[phone]' -map '[sound]' -f null -
