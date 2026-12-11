#!/bin/bash
# full proxy render in heavy-lane chunks (each hold well under 120 s) -> out/$1.mp4
cd ~/workspace/section-zero/polish/pipeline/jobs/J0047-proto; export MUSE_REVIEW_PORTFILE=/tmp/j0047-review.json
M=${2:-portrait}; SCALE=${3:-0.75}
python3 gen_p035b.py $M > out/gen_$1.log
rm -f out/$1_c*.mp4 out/$1_list.txt
for c in "0 2.375" "2.375 4.75" "4.75 7.125" "7.125 9.5"; do
  set -- $1 $c; N=$1; A=$2; B=$3
  ~/workspace/section-zero/polish/tools/render_slot.sh ~/workspace/tools/venv-capture/bin/python system/capture/review.py system/scenes/proto/p035_$M.json --time $A $B --fps 24 --scale $SCALE --quality 88 --crf 20 --no-audio --no-overlay -o out/${N}_c$A.mp4 2>&1 | grep -E "frames|rror"
  echo "file '${N}_c$A.mp4'" >> out/${N}_list.txt
done
ffmpeg -loglevel error -y -f concat -safe 0 -i out/${N}_list.txt -c copy out/$N.mp4
ffprobe -v error -show_entries format=duration:stream=width,height,nb_frames -of compact out/$N.mp4
