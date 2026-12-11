#!/bin/bash
J=/home/hatch/workspace/section-zero/polish/plans/jobs/J0053-p032-fix; W=/home/hatch/workspace/section-zero/polish/pipeline/jobs/p032-3dline-wt
while ! grep -q IDDONE $J/times.txt 2>/dev/null; do sleep 3; done
PY=/home/hatch/workspace/tools/venv-capture/bin/python; RS=/home/hatch/workspace/section-zero/polish/tools/render_slot.sh
cd $W; ST=system/scenes/tests/space3d-style-test.json
r(){ name=$1; frames=$2; scene=$3; RENDER_LANE=fast $RS $PY system/capture/capture2.py $scene - --only $frames --png-dir $J/$name >> $J/$name.log 2>&1; echo "$name $frames rc=$? $(TZ=America/New_York date '+%T')" >> $J/times.txt; }
r t3b2 "$(seq -s, 60 2 80)" $ST; r t3b2 "$(seq -s, 82 2 102)" $ST; r t3b2 "$(seq -s, 104 2 120)" $ST
r t3b2s "$(seq -s, 0 15 75)" $ST; r t3b2s "$(seq -s, 135 15 179)" $ST
r t1b "0,48,108,168" system/scenes/tests/space3d-test.json
echo R2DONE >> $J/times.txt
