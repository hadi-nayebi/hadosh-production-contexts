#!/bin/bash
# RU3 proof frames via render.py (same path as final render; no GRID_EDGE_FADE, as v5).
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender
OUT=$R/unit3-ravi-v3/render-v6/proof; mkdir -p "$OUT"
q=$(date +%s); echo "QUEUE_START $(date '+%F %T %Z')"
flock -w 3600 "$R/render-slot/blender.lock" bash -c '
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender
OUT=$R/unit3-ravi-v3/render-v6/proof
export PATH=$HOME/workspace/tools/blender-4.3.2:$PATH
unset GRID_EDGE_FADE
echo "SLOT_ACQUIRED $(date "+%F %T %Z")"
cd $R/unit3-ravi-v3/work/project || exit 1
for f in 2000 2700 2970 3800; do
  rm -f "$OUT/f$f.mp4"
  t=$(date +%s); echo "PROOF f$f start $(date +%T)"
  python3 render.py 3 "$OUT/f$f.mp4" --start $f --end $f \
    --scene "$R/unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend" \
    > "$OUT/f$f.log" 2>&1
  rc=$?; echo "PROOF f$f rc=$rc work_s=$(( $(date +%s)-t ))"
  [ $rc -ne 0 ] && { tail -20 "$OUT/f$f.log"; exit $rc; }
done
echo "PROOFS_DONE $(date "+%F %T %Z")"
'
rc=$?; echo "TOTAL_S=$(( $(date +%s)-q )) rc=$rc"
exit $rc
