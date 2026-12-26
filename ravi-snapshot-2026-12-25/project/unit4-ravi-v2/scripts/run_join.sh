#!/bin/bash
# Unit 4 v3 step 2 runner: once Unit 3's fixed last frame is handed off (unit3-ravi-v3/handoff/u3-f4084.png +
# u3-f4084-cards.json), copy its frame-4084 state into Unit 4's opening hold and prove f1 against it.
# usage: run_join.sh [U3_SCENE]   (default: the fixed Unit 3 v3 scene)
set -euo pipefail
R=/home/hatch/workspace/projects/section-zero-blender
U4=$R/unit4-ravi-v2; S=$U4/work/project/opening; B=/home/hatch/workspace/tools/blender-4.3.2/blender
U3S=${1:-$R/unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v3.blend}
H=$R/unit3-ravi-v3/handoff
[ -f $H/u3-f4084.png ] && [ -f $H/u3-f4084-cards.json ] || { echo "waiting for U3 handoff"; exit 3; }
cd $U4
cp -n $S/Picture-04-Ravi-v3.blend scratch-v3/Picture-04-Ravi-v3-pre-join.blend
bash scripts/bl.sh timeout 300 $B --factory-startup -b -t 1 $U3S -P scripts/list_labels.py -- $U4/scratch-v3/u3fixed-labels-4084.json 4084
bash scripts/bl.sh timeout 400 $B --factory-startup -b -t 1 $S/Picture-04-Ravi-v3.blend -P scripts/u4_join.py -- \
  $U4/scratch-v3/u3fixed-labels-4084.json $S/Picture-04-Ravi-v3.blend apply
bash scripts/frame.sh $S/Picture-04-Ravi-v3.blend 1 checks/v3-f1.png
python3 scripts/join_diff.py $H/u3-f4084.png checks/v3-f1.png checks/v3-join-diff.json
for f in 300 1139 1514; do bash scripts/frame.sh $S/Picture-04-Ravi-v3.blend $f checks/v3-f$f.png; done
bash scripts/bl.sh timeout 300 $B --factory-startup -b -t 1 $S/Picture-04-Ravi-v3.blend -P scripts/u4_gaps.py -- \
  $U4/checks/v3-gaps.json 1 20 40 60 80 97 120 150 300 528 700 932 1095 1139 1216 1514 1530 1700 1788
echo JOIN RUN DONE
