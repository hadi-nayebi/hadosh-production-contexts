#!/bin/bash
J=/home/hatch/workspace/section-zero/polish/plans/jobs/J0049-ver-p032; cd $J
while ! grep -q new1 id_times.txt; do sleep 2; done
PY=/home/hatch/workspace/tools/venv-capture/bin/python; RS=/home/hatch/workspace/section-zero/polish/tools/render_slot.sh; S=system/scenes/section-zero-b001-035.final.json
F=15,300,600,900,1200,1500,1800,2100,2400,2700,3000,3300,3600,3870,4200,4500,4800,5400,6300,7150
(cd basetree && RENDER_LANE=fast $RS $PY system/capture/capture2.py $S - --only $F --png-dir $J/id/base2) > id_base2.log 2>&1; echo "base2 rc=$? $(TZ=America/New_York date '+%T')" >> id_times.txt
(cd ../../../pipeline/jobs/p032-3dline-wt && RENDER_LANE=fast $RS $PY system/capture/capture2.py $S - --only $F --png-dir $J/id/new2) > id_new2.log 2>&1; echo "new2 rc=$? $(TZ=America/New_York date '+%T')" >> id_times.txt
W=/home/hatch/workspace/section-zero/polish/pipeline/jobs/p032-3dline-wt
cd $W
f1=$(seq -s, 0 6 174); RENDER_LANE=fast $RS $PY system/capture/capture2.py system/scenes/tests/space3d-test.json - --only $f1 --png-dir $J/t1 > $J/t1.log 2>&1; echo "t1 rc=$? $(TZ=America/New_York date '+%T')" >> $J/id_times.txt
f2=$(seq -s, 0 8 239); RENDER_LANE=fast $RS $PY system/capture/capture2.py system/scenes/tests/space3d-arc-test.json - --only $f2 --png-dir $J/t2 > $J/t2.log 2>&1; echo "t2 rc=$? $(TZ=America/New_York date '+%T')" >> $J/id_times.txt
f3=$(seq -s, 0 5 179); RENDER_LANE=fast $RS $PY system/capture/capture2.py system/scenes/tests/space3d-style-test.json - --only $f3 --png-dir $J/t3b > $J/t3b.log 2>&1; echo "t3b rc=$? $(TZ=America/New_York date '+%T')" >> $J/id_times.txt
f4=$(seq -s, 30 1 69); RENDER_LANE=fast $RS $PY system/capture/capture2.py system/scenes/tests/space3d-style-test.json - --only $f4 --png-dir $J/t3b_dense > $J/t3bd.log 2>&1; echo "t3b_dense rc=$? $(TZ=America/New_York date '+%T')" >> $J/id_times.txt
echo ALLDONE >> $J/id_times.txt
