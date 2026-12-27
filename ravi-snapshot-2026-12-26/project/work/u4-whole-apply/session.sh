#!/bin/bash
# U4-WHOLE-APPLY-BUILD Blender session. Caller holds render-slot/blender.lock.
# As-is: every step runs, failures listed, never stop the whole session.
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
W=work/u4-whole-apply
mkdir -p $W/checks ~/workspace/your_files/unit4-whole/stills work/u4-photo-reexpose
say() { echo "== $(TZ=America/New_York date '+%F %T') $*"; }
step() { say "$1"; shift; timeout "$1" "${@:2}" > "$W/checks/$LOG" 2>&1; rc=$?; say "$LOG rc $rc"; tail -3 "$W/checks/$LOG"; }

say "amber add to u4_props"
cp -n unit4-build/assets/u4_props.blend $W/u4_props.before-amber.blend
LOG=amber.log step amber 300 $B -b unit4-build/assets/u4_props.blend --factory-startup -t 2 --python-exit-code 1 -P $W/add_amber.py
grep -E "AMBER|REFUSE|appended" $W/checks/amber.log

for r in 1-680 681-1298 1299-1962; do
  LOG=preflight-$r.log step preflight-$r 900 $B -b --factory-startup -t 2 --python-exit-code 1 -P work/u4-gen-c1/preflight_l5.py -- unit4-build/spec $r
  grep "PREFLIGHT" $W/checks/preflight-$r.log | tail -5
done

LOG=build-whole.log step build-whole 1800 $B -b --factory-startup -t 2 --python-exit-code 1 -P kit/build_unit.py -- unit4-build/spec unit4-build/Picture-04-GEN-whole.blend
LOG=build-c01.log step build-c01 1200 $B -b --factory-startup -t 2 --python-exit-code 1 -P kit/build_unit.py -- unit4-build/spec unit4-build/Picture-04-GEN-c01.blend --range 1-680
LOG=build-c02.log step build-c02 1200 $B -b --factory-startup -t 2 --python-exit-code 1 -P kit/build_unit.py -- unit4-build/spec unit4-build/Picture-04-GEN-c02.blend --range 681-1298
LOG=build-c03.log step build-c03 1200 $B -b --factory-startup -t 2 --python-exit-code 1 -P kit/build_unit.py -- unit4-build/spec unit4-build/Picture-04-GEN-c03.blend --range 1299-1962
sha256sum unit4-build/Picture-04-GEN-whole.blend unit4-build/Picture-04-GEN-c01.blend unit4-build/Picture-04-GEN-c02.blend unit4-build/Picture-04-GEN-c03.blend

mkdir -p unit4-build/dump-gen-whole unit4-build/dump-gen-c01 unit4-build/dump-gen-c02 unit4-build/dump-gen-c03
for d in dump-gen-whole dump-gen-c01 dump-gen-c02 dump-gen-c03; do
  for f in unit4-build/dump/v3.*; do ln -f "$f" "unit4-build/$d/$(basename "$f")"; done
done
LOG=dump-whole.log step dump-whole 2400 $B -b unit4-build/Picture-04-GEN-whole.blend --factory-startup -t 2 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- unit4-build/dump-gen-whole gen 1-1962 --look spec:unit4-build/spec/look.json
LOG=dump-c01.log step dump-c01 1200 $B -b unit4-build/Picture-04-GEN-c01.blend --factory-startup -t 2 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- unit4-build/dump-gen-c01 gen 1-710 --look spec:unit4-build/spec/look.json
LOG=dump-c02.log step dump-c02 1200 $B -b unit4-build/Picture-04-GEN-c02.blend --factory-startup -t 2 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- unit4-build/dump-gen-c02 gen 651-1328 --look spec:unit4-build/spec/look.json
LOG=dump-c03.log step dump-c03 1200 $B -b unit4-build/Picture-04-GEN-c03.blend --factory-startup -t 2 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- unit4-build/dump-gen-c03 gen 1269-1962 --look spec:unit4-build/spec/look.json

say "photo pristine copy"
rm -f unit4-build/Picture-04-GEN-whole-preapply.blend
cp unit4-build/Picture-04-GEN-whole.blend unit4-build/Picture-04-GEN-whole-preapply.blend
LOG=photo-reexpose.log step photo-reexpose 900 $B -b unit4-build/Picture-04-GEN-whole.blend --factory-startup -t 2 --python-exit-code 1 -P work/u4-photo-c2/photo_reexpose_u4_whole.py -- --dump-prefix unit4-build/dump-gen-whole/gen --out-dir work/u4-photo-reexpose
LOG=photo-extract.log step photo-extract 300 $B -b unit4-build/Picture-04-GEN-whole-preapply.blend --factory-startup -t 2 --python-exit-code 1 -P work/u4-photo-c2/extract_old_packed.py -- --spec unit4-build/spec/photo.json
LOG=photo-apply.log step photo-apply 300 $B -b unit4-build/Picture-04-GEN-whole.blend --factory-startup -t 2 --python-exit-code 1 -P kit/photo_apply.py -- apply --spec unit4-build/spec/photo.json --kind draft
LOG=photo-still-basis.log step photo-still-basis 600 $B -b unit4-build/Picture-04-GEN-whole.blend --factory-startup -t 2 --python-exit-code 1 --python-expr "import bpy; s=bpy.context.scene; s.render.resolution_percentage=40; s.cycles.samples=1" -o work/u4-photo-reexpose/still-basis-#### -F PNG -f 750
rm -f unit4-build/Picture-04-GEN-whole-retimed.blend
LOG=retime-whole.log step retime-whole 900 $B -b unit4-build/Picture-04-GEN-whole.blend --factory-startup -t 2 --python-exit-code 1 -P kit/retime_scene.py -- --pauses '[[119,-9],[1290,-3]]' --expect 1950 --out unit4-build/Picture-04-GEN-whole-retimed.blend
grep RETIME $W/checks/retime-whole.log
LOG=photo-still-retimed.log step photo-still-retimed 600 $B -b unit4-build/Picture-04-GEN-whole-retimed.blend --factory-startup -t 2 --python-exit-code 1 --python-expr "import bpy; s=bpy.context.scene; s.render.resolution_percentage=40; s.cycles.samples=1" -o work/u4-photo-reexpose/still-retimed-#### -F PNG -f 741

say "full-res stills (1962 basis, whole blend after photo apply)"
for f in 600 696 750 1064 1112 1501 1610 1950 1962; do
  LOG=still-$f.log step still-$f 600 $B -b unit4-build/Picture-04-GEN-whole.blend --factory-startup -t 2 --python-exit-code 1 --python-expr "import bpy; s=bpy.context.scene; s.render.resolution_percentage=100" -o ~/workspace/your_files/unit4-whole/stills/u4-whole-f#### -F PNG -f $f
done
ls -la ~/workspace/your_files/unit4-whole/stills/
say "SESSION DONE"
