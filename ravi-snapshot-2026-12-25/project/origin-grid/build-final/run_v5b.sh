#!/bin/bash
# B2: Unit 5 v5 -> v5b scene fix (B shrink + underlines) then full render to deliver/Unit-05-Ravi-v5b.mp4.
# Exit 75 = render slot busy (do other work, rerun). Exit 3 = fix proofs failed (scene not saved).
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender; BF=$R/origin-grid/build-final; P=$R/unit5-ravi-v2/project
B=/home/hatch/workspace/tools/blender-4.3.2/blender
cd $R
if [ ! -s $P/Direction-05-Ravi-v5b.blend ]; then
  exec 9>$R/render-slot/blender.lock; flock -w 60 9 || { echo "render slot busy"; exit 75; }
  date +%H:%M:%S > $BF/v5b-fix-start.txt
  V5B_K=${V5B_K:-} PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=2 timeout 1500 $B -b $P/Direction-05-Ravi-v5.blend -t 2 --python-exit-code 1 \
     -P $BF/v5b_fix.py -- $P/Direction-05-Ravi-v5b.blend $BF/v5b-fix.json > $BF/v5b-fix.log 2>&1
  rc=$?; flock -u 9; exec 9>&-
  grep -E "CHOSEN|REPORT|SPLICE|OUTSIDE|INSIDE|UNDERLINES|KEY TIMES|V5B|Error|NO SCALE" $BF/v5b-fix.log | cut -c1-600
  [ $rc = 0 ] || { echo "fix rc=$rc"; exit $rc; }
fi
date +%H:%M:%S > $BF/v5b-render-start.txt
bash $R/unit5-ravi-v2/flicker/render_v4_full.sh $P/Direction-05-Ravi-v5b.blend $R/unit5-ravi-v2/deliver/Unit-05-Ravi-v5b.mp4
