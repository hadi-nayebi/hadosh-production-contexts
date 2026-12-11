#!/bin/bash
J=/home/hatch/workspace/section-zero/polish/plans/jobs/J0053-p032-fix; W=/home/hatch/workspace/section-zero/polish/pipeline/jobs/p032-3dline-wt
PY=/home/hatch/workspace/tools/venv-capture/bin/python; RS=/home/hatch/workspace/section-zero/polish/tools/render_slot.sh
cd $W
r(){ name=$1; frames=$2; scene=$3; RENDER_LANE=fast $RS $PY system/capture/capture2.py $scene - --only $frames --png-dir $J/$name >> $J/$name.log 2>&1; echo "$name $frames rc=$? $(TZ=America/New_York date '+%T')" >> $J/times.txt; }
echo "start $(TZ=America/New_York date '+%T')" >> $J/times.txt
ST=system/scenes/tests/space3d-style-test.json
r t3b "$(seq -s, 60 2 80)" $ST; r t3b "$(seq -s, 82 2 102)" $ST; r t3b "$(seq -s, 104 2 120)" $ST
r t3bs "$(seq -s, 0 15 75)" $ST; r t3bs "$(seq -s, 135 15 179)" $ST
r t2 "$(seq -s, 0 16 112)" system/scenes/tests/space3d-arc-test.json; r t2 "$(seq -s, 120 8 160)" system/scenes/tests/space3d-arc-test.json; r t2 "$(seq -s, 168 16 239)" system/scenes/tests/space3d-arc-test.json
r t1 "$(seq -s, 0 12 84)" system/scenes/tests/space3d-test.json; r t1 "$(seq -s, 96 12 174)" system/scenes/tests/space3d-test.json
echo ALLDONE >> $J/times.txt
