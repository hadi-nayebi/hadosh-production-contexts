#!/bin/bash
J=/home/hatch/workspace/section-zero/polish/plans/jobs/J0053-p032-fix
while ! grep -q ALLDONE $J/times.txt 2>/dev/null; do sleep 3; done
PY=/home/hatch/workspace/tools/venv-capture/bin/python; RS=/home/hatch/workspace/section-zero/polish/tools/render_slot.sh; S=system/scenes/section-zero-b001-035.final.json
F=15,600,1500,2400,3000,3600,3870,4800,6300,7150
echo "id start $(TZ=America/New_York date '+%T')" >> $J/times.txt
(cd /home/hatch/workspace/section-zero/polish/plans/jobs/J0049-ver-p032/basetree && RENDER_LANE=fast $RS $PY system/capture/capture2.py $S - --only $F --png-dir $J/id/base) > $J/id_base.log 2>&1; echo "id base rc=$? $(TZ=America/New_York date '+%T')" >> $J/times.txt
(cd /home/hatch/workspace/section-zero/polish/pipeline/jobs/p032-3dline-wt && RENDER_LANE=fast $RS $PY system/capture/capture2.py $S - --only $F --png-dir $J/id/new) > $J/id_new.log 2>&1; echo "id new rc=$? $(TZ=America/New_York date '+%T')" >> $J/times.txt
echo IDDONE >> $J/times.txt
