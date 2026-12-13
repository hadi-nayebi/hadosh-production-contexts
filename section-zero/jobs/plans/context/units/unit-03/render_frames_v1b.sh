#!/bin/bash
# Unit 3 v1 frames: staging measurement scene (u03-measure.json = staging root/fragments b001-040 blob-exact), heavy lane, chunks of 6
cd ~/workspace/section-zero/polish/work/u03-staging/system
OUT=~/workspace/section-zero/polish/plans/context/units/unit-03/groundtruth/v1/raw
for c in 4619,4886; do
 RENDER_SLOTS=1 bash ~/workspace/section-zero/polish/tools/render_slot.sh nice -n 10 ~/workspace/tools/venv-capture/bin/python capture/capture2.py scenes/u03-measure.json - --only $c --png-dir $OUT --no-audio 2>&1 | tail -2
 echo "chunk $c done $(date +%T)"
done
echo ALLDONE
