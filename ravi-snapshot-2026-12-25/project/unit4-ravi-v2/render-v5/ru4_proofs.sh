#!/bin/bash
# RU4 proof frames via render.py (same path as final render), GRID_EDGE_FADE=1 as v4c.
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender
OUT=$R/unit4-ravi-v2/render-v5/proof; mkdir -p "$OUT"
SCENE=$R/unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v5-C5.blend
export PATH=$HOME/workspace/tools/blender-4.3.2:$PATH GRID_EDGE_FADE=1
q=$(date +%s); echo "QUEUE_START $(date '+%F %T %Z')"
flock -w 3600 "$R/render-slot/blender.lock" bash -c '
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender
OUT=$R/unit4-ravi-v2/render-v5/proof
SCENE=$R/unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v5-C5.blend
export PATH=$HOME/workspace/tools/blender-4.3.2:$PATH GRID_EDGE_FADE=1
echo "SLOT_ACQUIRED $(date "+%F %T %Z")"
cd $R/unit4-ravi-v2/work/project || exit 1
for f in 20 300 750 1100 1900; do
  rm -f "$OUT/f$f.mp4"
  t=$(date +%s); echo "PROOF f$f start $(date +%T)"
  python3 render.py 4 "$OUT/f$f.mp4" --start $f --end $f --scene "$SCENE" > "$OUT/f$f.log" 2>&1
  rc=$?; echo "PROOF f$f rc=$rc work_s=$(( $(date +%s)-t ))"
  [ $rc -ne 0 ] && { tail -20 "$OUT/f$f.log"; exit $rc; }
done
echo "PROOFS_DONE $(date "+%F %T %Z")"
'
rc=$?; echo "TOTAL_S=$(( $(date +%s)-q )) rc=$rc"
exit $rc
