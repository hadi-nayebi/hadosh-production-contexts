#!/bin/bash
J=/home/hatch/workspace/section-zero/polish/plans/jobs/J0058-ver-p032-r2
PY=/home/hatch/workspace/tools/venv-capture/bin/python; RS=/home/hatch/workspace/section-zero/polish/tools/render_slot.sh
S=system/scenes/section-zero-b001-035.final.json; F=45,900,1800,2700,3300,3870,4200,5400,6600,7000
t(){ echo "$1 $(TZ=America/New_York date '+%T')" >> $J/times.txt; }
t "id start"; [ -n "$SKIPBASE" ] || {
(cd $J/base && RENDER_LANE=fast $RS $PY system/capture/capture2.py $S - --only $F --png-dir $J/id/base) > $J/id_base.log 2>&1; t "id base rc=$?"; }
(cd $J/new && RENDER_LANE=fast $RS $PY system/capture/capture2.py $S - --only $F --png-dir $J/id/new) > $J/id_new.log 2>&1; t "id new rc=$?"
cd $J/new
r(){ RENDER_LANE=fast $RS $PY system/capture/capture2.py $3 - --only $2 --png-dir $J/$1 >> $J/$1.log 2>&1; t "$1 rc=$?"; }
ST=system/scenes/tests/space3d-style-test.json
r t3b "$(seq -s, 60 4 116)" $ST
r t3bz "$(seq -s, 82 1 96)" $ST
r t3bs "0,15,30,45,135,150,165,179" $ST
r t2 "$(seq -s, 0 24 72),$(seq -s, 90 3 129),150,190,239" system/scenes/tests/space3d-arc-test.json
r t1 "$(seq -s, 0 12 168)" system/scenes/tests/space3d-test.json
t ALLDONE
