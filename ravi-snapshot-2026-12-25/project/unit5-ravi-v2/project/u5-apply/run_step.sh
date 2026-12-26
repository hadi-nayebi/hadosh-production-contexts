#!/bin/bash
# U5-apply one step: run_step.sh <id> <in.blend> <out.blend> <script> [extra args]
# One bounded flock wait per step; A_OUT (A01-A03) and A_SAVE (others) both set to <out>.
set -u
cd ~/workspace/projects/section-zero-blender
ID=$1; IN=$2; OUT=$3; SCRIPT=$4; shift 4
LOG=unit5-ravi-v2/project/u5-apply/logs/$ID.log
mkdir -p "$(dirname "$LOG")"
[ -e "$OUT" ] && { echo "refuse: $OUT exists"; exit 3; }
Q=$(date +%s.%N)
flock -w 1200 -E 75 render-slot/blender.lock bash -c "
  echo SLOT_ACQUIRED \$(date '+%F %T') queue_s=\$(python3 -c \"import time;print(round(time.time()-$Q,1))\")
  W=\$(date +%s.%N)
  A_OUT='$OUT' A_SAVE='$OUT' timeout 1200 ~/workspace/tools/blender-4.3.2/blender -b '$IN' -t 2 --python-exit-code 1 --python '$SCRIPT' $* 
  rc=\$?
  echo WORK_S \$(python3 -c \"import time;print(round(time.time()-\$W,1))\") rc=\$rc
  exit \$rc" > "$LOG" 2>&1
rc=$?
echo "$ID rc=$rc"; grep -E "SLOT_ACQUIRED|WORK_S" "$LOG"
exit $rc
