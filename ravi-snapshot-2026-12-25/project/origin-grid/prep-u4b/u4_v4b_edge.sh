#!/bin/bash
# Unit 4 v4b: grid lines that leave the picture dissolve inside it (review-v4 flag; Hadi 19:50 rule).
# Steps (each idempotent, each Blender entry under flock -w 60; exit 75 = slot busy, rerun later, never wait-loop):
#   apply   apply_edge.py: Picture-04-Ravi-v4.blend -> Picture-04-Ravi-v4b.blend (v4 never written; asserts key
#           times, key values and mesh geometry unchanged; only the grid 'fade' attribute changes). With PROOF=dir
#           it also renders the isolated-grid proof frames (that is the rehearsed proof run).
#   b040    ONLY if the proof shows f697 changed: re-expose B040 from v4b at f697 (expose4.py) and pack into v4b.
#           Then Unit 5 photo 02 (538-706) also needs the new print (flag, not done here).
#   render  render.py 4 range 77..1802 --scene v4b -> OUT/grid-77-1802.mp4 (measured: 5 min 22 s for v4, same scene size)
#   splice  + verify: reuse origin-grid/prep-u4/u4_v4_fade.sh splice verify (v3 head/tail, CRF 15, audio stream-copied,
#           1962 frames) -> OUT/Unit-04-Ravi-v4.mp4, renamed OUT/Unit-04-Ravi-v4b.mp4
#   deliver copy to unit4-ravi-v2/deliver/Unit-04-Ravi-v4b.mp4
# Usage: u4_v4b_edge.sh [steps...]   default: apply render splice deliver   (add b040 after apply only if needed)
set -euo pipefail
R=/home/hatch/workspace/projects/section-zero-blender; HERE=$R/origin-grid/prep-u4b
PROJ=$R/unit4-ravi-v2/work/project; OUT=$R/unit4-ravi-v2/render-v4b; mkdir -p "$OUT"
V4=$PROJ/opening/Picture-04-Ravi-v4.blend; V4B=$PROJ/opening/Picture-04-Ravi-v4b.blend
LOCK=$R/render-slot/blender.lock; BL=~/workspace/tools/blender-4.3.2/blender; export PATH=~/workspace/tools/blender-4.3.2:$PATH
CACHE=$R/unit4-ravi-v2/render-v2/seg/direction_55t36ap5/direction_6psdgvpr
log(){ echo "[$(date +%H:%M:%S)] $*"; }
for s in ${*:-apply render splice deliver}; do case $s in
apply)
  [ -e "$V4B" ] && { log "apply: v4b exists, leaving it"; continue; }
  h0=$(sha256sum "$V4" | cut -c1-16)
  env CACHE=$CACHE ${PROOF:+PROOF=$PROOF PFRAMES=$PFRAMES} flock -w 60 "$LOCK" "$BL" -b "$V4" -t 2 --python-exit-code 1 \
     -P "$HERE/apply_edge.py" -- "$V4B" "$OUT/apply-v4b.json" > "$OUT/apply-v4b.log" 2>&1 \
     || { grep -q "EDGE OK" "$OUT/apply-v4b.log" || { grep -qE "Traceback|Error" "$OUT/apply-v4b.log" && { log "apply FAILED"; tail -8 "$OUT/apply-v4b.log"; exit 1; }; log "slot busy"; exit 75; }; }
  grep "EDGE OK" "$OUT/apply-v4b.log"; [ "$(sha256sum "$V4" | cut -c1-16)" = "$h0" ] && log "apply: v4 untouched ($h0)" ;;
b040)
  printf 'import bpy\nbpy.ops.wm.save_mainfile(compress=True)\nprint("SAVED")\n' > "$OUT/save.py"
  env CACHE=$CACHE DEST=$OUT/B040-exposure-v4b.png flock -w 60 "$LOCK" "$BL" -b "$V4B" -t 2 --python-exit-code 1 \
     -P $R/unit5-ravi-v2/photos/expose4.py -P "$OUT/save.py" > "$OUT/b040.log" 2>&1 || { grep -q SAVED "$OUT/b040.log" || { log "b040 failed/slot busy"; exit 75; }; }
  grep -E "EXPOSED|SAVED" "$OUT/b040.log" ;;
render)
  G=$OUT/grid-77-1802.mp4; [ -s "$G" ] && { log "render: exists"; continue; }
  cd "$PROJ"; log "render: 77..1802 start"
  flock -w 60 "$LOCK" python3 render.py 4 "$G" --start 77 --end 1802 --scene "$V4B" > "$OUT/render-77-1802.log" 2>&1 \
     || { [ -s "$G" ] || { grep -qE "Traceback|Error" "$OUT/render-77-1802.log" && { log "render FAILED"; exit 1; }; log "slot busy"; exit 75; }; }
  log "render: done" ;;
splice)
  bash $R/origin-grid/prep-u4/u4_v4_fade.sh "$PROJ" "$OUT" 77 1802 splice verify
  mv -f "$OUT/Unit-04-Ravi-v4.mp4" "$OUT/Unit-04-Ravi-v4b.mp4"; log "splice: $OUT/Unit-04-Ravi-v4b.mp4" ;;
deliver)
  cp -n "$OUT/Unit-04-Ravi-v4b.mp4" $R/unit4-ravi-v2/deliver/; log "delivered unit4-ravi-v2/deliver/Unit-04-Ravi-v4b.mp4" ;;
*) echo "unknown step $s"; exit 2;; esac; done
