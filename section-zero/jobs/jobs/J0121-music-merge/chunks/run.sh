#!/bin/bash
# J0121: whole-mix browser render in <=140 s ranges, one render-slot hold each
cd ~/workspace/section-zero/polish; J=plans/jobs/J0121-music-merge
for r in "0 140" "140 280" "280 420" "420 560" "560 700" "700 825.768"; do set -- $r
  [ -s $J/chunks/mix_$1.wav ] && continue
  echo "$(TZ=America/New_York date +%T) start $1-$2"
  timeout 600 bash pipeline/wt/tools/render_slot.sh ~/workspace/tools/venv-capture/bin/python $J/wt/system/capture/capture2.py $J/wt/system/scenes/section-zero-b001-035.final.json - --audio-only $J/chunks/mix_$1.wav --audio-range $1 $2 || echo FAIL $1
  echo "$(TZ=America/New_York date +%T) end $1-$2"
done; echo ALLDONE
