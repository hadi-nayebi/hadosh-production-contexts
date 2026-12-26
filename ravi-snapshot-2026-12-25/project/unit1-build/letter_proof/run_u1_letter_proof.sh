#!/usr/bin/env bash
# U1-LETTER-PROOF wrapper. Ravi admits it (one Blender at a time):
#   cd ~/workspace/projects/section-zero-blender && timeout 300 flock -w 60 render-slot/blender.lock \
#     bash unit1-build/letter_proof/run_u1_letter_proof.sh
# Renders GEN (and FIX1, unless its frames already exist) at the frames chosen by pick_frames.py, read-only,
# then builds the contact sheet. Exits non-zero if any reference file changes.
set -euo pipefail
ROOT=~/workspace/projects/section-zero-blender
cd "$ROOT"
B=~/workspace/tools/blender-4.3.2/blender
LP=unit1-build/letter_proof
OUT=unit1-build/proof/letters
GEN=unit1-final/Atelier-Ravi-GEN.blend
FIX1=unit1-final/Atelier-Ravi-FIX1.blend
FIX1_SHA=e05a19d5a8e38df839c4c9251bd9b22fd865178642b93e2d11fdf72c44125a39

python3 $LP/pick_frames.py > $OUT/pick.log
FR=$(python3 -c "import json;print(','.join(str(f) for f in json.load(open('$OUT/frames.json'))['frames']))")
echo "frames $FR"
G0=$(sha256sum $GEN | cut -d' ' -f1); F0=$(sha256sum $FIX1 | cut -d' ' -f1); M0=$(sha256sum unit1-final/Atelier-Ravi-FINAL.blend | cut -d' ' -f1)
[ "$F0" = "$FIX1_SHA" ] || { echo "FIX1 SHA mismatch before"; exit 3; }

# old shipped frames (what Hadi watched): mp4 frame index = scene frame - 1
for f in ${FR//,/ }; do
  [ -f $OUT/OLD-f$(printf %04d $f).png ] || ffmpeg -v error -y -i unit1-final/Unit-01-Ravi-FINAL.mp4 \
     -vf "select=eq(n\,$((f-1)))" -vframes 1 $OUT/OLD-f$(printf %04d $f).png
done

timeout 140 $B -b $GEN --factory-startup -t 2 --python-exit-code 1 -P $LP/render_letters.py -- GEN $OUT $FR 2>&1 | tee $OUT/render-GEN.log | grep -E "LETTER|Error|Traceback" || true
NEED_FIX1=0
for f in ${FR//,/ }; do [ -f $OUT/FIX1-f$(printf %04d $f).png ] || NEED_FIX1=1; done
if [ $NEED_FIX1 = 1 ]; then
  timeout 140 $B -b $FIX1 --factory-startup -t 2 --python-exit-code 1 -P $LP/render_letters.py -- FIX1 $OUT $FR 2>&1 | tee $OUT/render-FIX1.log | grep -E "LETTER|Error|Traceback" || true
fi

G1=$(sha256sum $GEN | cut -d' ' -f1); F1=$(sha256sum $FIX1 | cut -d' ' -f1); M1=$(sha256sum unit1-final/Atelier-Ravi-FINAL.blend | cut -d' ' -f1)
[ "$G0" = "$G1" ] && [ "$F0" = "$F1" ] && [ "$M0" = "$M1" ] && echo "REFERENCE FILES UNCHANGED" || { echo "REFERENCE FILE CHANGED"; exit 4; }
grep -q "LETTER GEN DONE" $OUT/render-GEN.log || { echo "GEN render incomplete"; exit 5; }
[ $NEED_FIX1 = 0 ] || grep -q "LETTER FIX1 DONE" $OUT/render-FIX1.log || { echo "FIX1 render incomplete"; exit 6; }
python3 $LP/contact_sheet.py
echo "U1 LETTER PROOF DONE"
