#!/bin/bash
# Unit 5 v1 survey: staging measurement copy work/u04-staging (muse/sz-next 92fbad7 blob-exact for b046-050/b056-060; b051-055 lacks LAYER-B055-4 e27f304 pulse; root differs only by 22e207d clock doc, picture unchanged)
cd ~/workspace/section-zero/polish/work/u04-staging/system
OUT=~/workspace/section-zero/polish/plans/context/units/unit-05/groundtruth/survey
RENDER_SLOTS=1 bash ~/workspace/section-zero/polish/tools/render_slot.sh nice -n 10 ~/workspace/tools/venv-capture/bin/python capture/capture2.py scenes/section-zero-b001-035.final.json - --audio-only $HOME/workspace/section-zero/polish/work/u05-pdf/mix.wav --audio-range 312 372 2>&1 | tail -2
echo audio done $(date +%T)
FR=$(python3 -c "print(','.join(str(round(t*30)) for t in [x/2 for x in range(631,742,9)]))")
RENDER_SLOTS=1 bash ~/workspace/section-zero/polish/tools/render_slot.sh nice -n 10 ~/workspace/tools/venv-capture/bin/python capture/capture2.py scenes/section-zero-b001-035.final.json - --only $FR --png-dir $OUT --no-audio 2>&1 | tail -2
echo ALLDONE $(date +%T)
