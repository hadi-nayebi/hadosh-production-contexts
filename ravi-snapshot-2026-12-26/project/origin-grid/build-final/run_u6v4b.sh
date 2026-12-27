#!/bin/bash
# Unit 6 v4 -> v4b (axes fade + 5->6 head ease) then full render to deliver/Unit-06-Ravi-v4b.mp4. Exit 75 = slot busy.
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender; BF=$R/origin-grid/build-final; S=$R/unit6-ravi-v2/work/project/unit-06
B=/home/hatch/workspace/tools/blender-4.3.2/blender
cd $R
if [ ! -s $S/Direction-06-Ravi-v4b.blend ]; then
  exec 9>$R/render-slot/blender.lock; flock -w 60 9 || { echo "render slot busy"; exit 75; }
  date +%H:%M:%S > $BF/u6v4b-fix-start.txt
  PYTHONUNBUFFERED=1 timeout 900 $B -b $S/Direction-06-Ravi-v4.blend -t 2 --python-exit-code 1 \
     -P $BF/u6_v4b_fix.py -- $S/Direction-06-Ravi-v4b.blend $BF/u6v4b-fix.json > $BF/u6v4b-fix.log 2>&1
  rc=$?; flock -u 9; exec 9>&-
  grep -E "AXES|HEADS|U6 V4B|Error|Traceback|missing" $BF/u6v4b-fix.log | cut -c1-700
  [ $rc = 0 ] || { echo "fix rc=$rc"; exit $rc; }
fi
date +%H:%M:%S > $BF/u6v4b-render-start.txt
bash $R/unit6-ravi-v2/flicker/render_v3_full.sh $S/Direction-06-Ravi-v4b.blend $R/unit6-ravi-v2/deliver/Unit-06-Ravi-v4b.mp4
