#!/bin/bash
# review clip of candidate v2: changed sections + music join, through render_slot (heavy lane, warm heavy server)
cd "$(dirname "$0")"; RS=../../tools/render_slot.sh; PY=~/workspace/tools/venv-capture/bin/python
SC=cand2/system/scenes/section-zero-b001-035.final.json
seg() { RENDER_LANE=heavy $RS $PY -u cand2/system/capture/review.py $SC --time $1 $2 --fps 15 --tag "$3" -o clip/$4.mp4 2>&1 | while IFS= read -r l; do echo "$(date +%T) $4 $l"; done; }
seg 74.4 89.9 "v2 B015 new take (+6.00 s)" s1
seg 112.4 123.4 "v2 B019 new take (+2.28 s)" s2
seg 204.3 214.3 "v2 music join 208.28 s (bar 59 -> 35)" s3
seg 245.3 267.0 "v2 B035 new take + B035.1 hold, live B036 shifted +13.88 s" s4
ls clip
