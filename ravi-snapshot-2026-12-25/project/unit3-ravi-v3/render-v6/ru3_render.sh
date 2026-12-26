#!/bin/bash
# RU3 render 1251-4084: changed window is 1393-4084; 1251 is the last v5 keyframe
# <=1393, so the head 1-1250 stream-copies bit-identical (fastedit splice method).
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender
OUT=$R/unit3-ravi-v3/render-v6; mkdir -p "$OUT"
rm -f "$OUT/picture-1251-4084.mp4"
q=$(date +%s); echo "QUEUE_START $(date '+%F %T %Z')"
flock -w 3600 "$R/render-slot/blender.lock" bash -c '
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender
OUT=$R/unit3-ravi-v3/render-v6
export PATH=$HOME/workspace/tools/blender-4.3.2:$PATH
unset GRID_EDGE_FADE
echo "SLOT_ACQUIRED $(date "+%F %T %Z")"
cd $R/unit3-ravi-v3/work/project || exit 1
t=$(date +%s)
python3 render.py 3 "$OUT/picture-1251-4084.mp4" --start 1251 --end 4084 \
  --scene "$R/unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend" \
  > "$OUT/ru3-render.log" 2>&1
rc=$?; echo "RENDER rc=$rc work_s=$(( $(date +%s)-t ))"
[ $rc -ne 0 ] && tail -20 "$OUT/ru3-render.log"
exit $rc
'
rc=$?; echo "TOTAL_S=$(( $(date +%s)-q )) rc=$rc"
exit $rc
