#!/bin/bash
# Caller holds blender.lock. Rebuild whole spec (chunk C3 build refuses on
# pre-existing v3 dump unreadables), dump ending range, full-res stills.
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
W=work/u4-crt-amber-visible
echo "== $(date -u +%FT%TZ) build"
timeout 1200 $B -b --factory-startup -t 2 --python-exit-code 1 -P kit/build_unit.py -- unit4-build/spec $W/Picture-04-GEN-whole-fixed.blend > $W/build-fixed.log 2>&1; echo "build rc $?"
grep -E "L1 static|L4b hide|VERIFY hide|VERIFY composition" $W/build-fixed.log
mkdir -p $W/dump-fixed
for f in unit4-build/dump/v3.*; do ln -f "$f" "$W/dump-fixed/$(basename "$f")"; done
echo "== $(date -u +%FT%TZ) dump 1900-1962"
timeout 900 $B -b $W/Picture-04-GEN-whole-fixed.blend --factory-startup -t 2 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $W/dump-fixed gen 1900-1962 --look spec:unit4-build/spec/look.json > $W/dump-fixed.log 2>&1; echo "dump rc $?"
tail -n 3 $W/dump-fixed.log
for f in 1950 1962; do
 echo "== $(date -u +%FT%TZ) still $f"
 timeout 600 $B -b $W/Picture-04-GEN-whole-fixed.blend --factory-startup -t 2 --python-exit-code 1 --python-expr "import bpy; s=bpy.context.scene; s.render.resolution_percentage=100" -o $W/u4-amber-fixed-f#### -F PNG -f $f > $W/still-$f.log 2>&1; echo "still $f rc $?"
done
ls -la $W/*.png $W/Picture-04-GEN-whole-fixed.blend
echo SESSION DONE
