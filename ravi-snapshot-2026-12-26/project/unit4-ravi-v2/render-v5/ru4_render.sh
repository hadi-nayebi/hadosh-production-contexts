#!/bin/bash
# RU4 full render 1-1962 (silent picture), GRID_EDGE_FADE=1 as v4c. One bounded flock wait.
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender
OUT=$R/unit4-ravi-v2/render-v5; mkdir -p "$OUT"
rm -f "$OUT/picture-1-1962.mp4"
q=$(date +%s); echo "QUEUE_START $(date '+%F %T %Z')"
flock -w 3600 "$R/render-slot/blender.lock" bash -c '
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender
OUT=$R/unit4-ravi-v2/render-v5
export PATH=$HOME/workspace/tools/blender-4.3.2:$PATH GRID_EDGE_FADE=1
echo "SLOT_ACQUIRED $(date "+%F %T %Z")"
cd $R/unit4-ravi-v2/work/project || exit 1
t=$(date +%s)
python3 render.py 4 "$OUT/picture-1-1962.mp4" --start 1 --end 1962 \
  --scene "$R/unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v5-C5.blend" \
  > "$OUT/ru4-render.log" 2>&1
rc=$?; echo "RENDER rc=$rc work_s=$(( $(date +%s)-t ))"
[ $rc -ne 0 ] && tail -20 "$OUT/ru4-render.log"
exit $rc
'
rc=$?; echo "TOTAL_S=$(( $(date +%s)-q )) rc=$rc"
exit $rc
