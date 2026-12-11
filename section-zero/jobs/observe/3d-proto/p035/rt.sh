#!/bin/bash
# quick real-player check: 7 frames across the clip -> out/$1_sheet.png
cd ~/workspace/section-zero/polish/pipeline/jobs/J0047-proto; export MUSE_REVIEW_PORTFILE=/tmp/j0047-review.json
M=${2:-portrait}
python3 gen_p035b.py $M | tail -10
RENDER_LANE=fast RENDER_FRAMES=7 timeout 150 ~/workspace/section-zero/polish/tools/render_slot.sh ~/workspace/tools/venv-capture/bin/python system/capture/review.py system/scenes/proto/p035_$M.json --time 0 9.5 --fps 0.7 --scale 0.5 --no-audio --no-overlay -o out/$1.mp4 2>&1 | grep frames
W=270; [ $M = landscape ] && W=320
ffmpeg -loglevel error -y -i out/$1.mp4 -vf "scale=$W:-1,tile=7x1" -frames:v 1 out/$1_sheet.png
