#!/bin/bash
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender; T=$R/origin-grid/timing; W=$T/work
B=/home/hatch/workspace/tools/blender-4.3.2/blender
S=$R/unit6-ravi-v2/work/project/unit-06
bash $T/proof_clip.sh 5 $W/U5-timing-BC.blend 1600 1840 U5-B-timing || exit $?
bash $T/proof_clip.sh 5 $W/U5-timing-BC.blend 2820 3060 U5-C-timing || exit $?
if [ ! -s $W/U6-timing.blend ]; then
  exec 9>$R/render-slot/blender.lock; flock -w 60 9 || { echo "render slot busy"; exit 75; }
  echo "U6 retime start $(TZ=America/New_York date +%H:%M:%S)" >> $T/NOTES.md
  cd $S
  PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=2 timeout 1200 $B -b $S/Direction-06-Ravi-v4b.blend -t 2 --python-exit-code 1 \
    -P $T/retime_u6.py -- $W/U6-timing.blend $W/retime-u6.json > $W/retime-u6.log 2>&1
  rc=$?; flock -u 9; exec 9>&-
  grep -E "ORIGIN|REPORT|SPLICE|OUTSIDE|AXES|RETIME|Error|Trace" $W/retime-u6.log | cut -c1-400
  echo "U6 retime end $(TZ=America/New_York date +%H:%M:%S) rc=$rc" >> $T/NOTES.md
  [ $rc = 0 ] || exit $rc
fi
bash $T/proof_clip.sh 6 $W/U6-timing.blend 470 700 U6-D2-timing || exit $?
echo ALLDONE
