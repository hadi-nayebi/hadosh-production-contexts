#!/bin/bash
cd "$(dirname "$0")"; RS=../../tools/render_slot.sh; PY=~/workspace/tools/venv-capture/bin/python
for side in live cand; do
  sc=../live-promo/live/system/scenes/section-zero-b001-035.final.json; [ $side = cand ] && sc=cand2/system/scenes/section-zero-b001-035.final.json
  RENDER_LANE=heavy RENDER_FRAMES=120 $RS $PY -u ident_client.py $sc ident/$side times_$side.json ident/$side.json 2>&1 | while IFS= read -r l; do echo "$(date +%T) $side $l"; done
done
