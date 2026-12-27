#!/bin/bash
# U4-GEN-C2 Blender session. Caller holds render-slot/blender.lock.
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
W=work/u4-gen-c2
say() { echo "== $(TZ=America/New_York date +%T) $*"; }
say "preflight 681-1298"
timeout 900 $B -b --factory-startup -t 2 --python-exit-code 1 -P work/u4-gen-c1/preflight_l5.py -- unit4-build/spec 681-1298 > $W/checks/preflight-c2.log 2>&1
rc=$?; say "preflight rc $rc"; grep "PREFLIGHT" $W/checks/preflight-c2.log | tail -20
# faults listed in log; clean pass required before build per brief: stop if FAULTS total >0
if grep -q "PREFLIGHT FAULTS total [1-9]" $W/checks/preflight-c2.log; then say "PREFLIGHT FAULTS - stopping"; exit 2; fi
[ $rc -eq 0 ] || exit 1
say "build c02 681-1298"
timeout 1200 $B -b --factory-startup -t 2 --python-exit-code 1 -P kit/build_unit.py -- unit4-build/spec unit4-build/Picture-04-GEN-c02.blend --range 681-1298 > $W/checks/build-c02.log 2>&1
rc=$?; say "build c02 rc $rc"; [ $rc -eq 0 ] || exit 1
sha256sum unit4-build/Picture-04-GEN-c02.blend
mkdir -p unit4-build/dump-gen-c02
for f in unit4-build/dump/v3.*; do ln -f "$f" "unit4-build/dump-gen-c02/$(basename "$f")"; done
say "dump c02 651-1328"
timeout 1200 $B -b unit4-build/Picture-04-GEN-c02.blend --factory-startup -t 2 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- unit4-build/dump-gen-c02 gen 651-1328 --look spec:unit4-build/spec/look.json > $W/checks/dump-c02.log 2>&1
rc=$?; say "dump c02 rc $rc"; [ $rc -eq 0 ] || exit 1
say "retime c02"
rm -f unit4-build/Picture-04-GEN-c02-retimed.blend
timeout 600 $B -b -t 2 unit4-build/Picture-04-GEN-c02.blend --python-exit-code 1 -P kit/retime_scene.py -- --pauses '[[119,-9],[1290,-3]]' --out unit4-build/Picture-04-GEN-c02-retimed.blend > $W/checks/retime-c02.log 2>&1
rc=$?; say "retime c02 rc $rc"; grep RETIME $W/checks/retime-c02.log; [ $rc -eq 0 ] || exit 1
say "build c01 1-680 (NE-1 re-draft)"
timeout 1200 $B -b --factory-startup -t 2 --python-exit-code 1 -P kit/build_unit.py -- unit4-build/spec unit4-build/Picture-04-GEN-c01.blend --range 1-680 > $W/checks/build-c01-ne1.log 2>&1
rc=$?; say "build c01 rc $rc"; [ $rc -eq 0 ] || exit 1
sha256sum unit4-build/Picture-04-GEN-c01.blend
say "dump c01 1-710"
timeout 1200 $B -b unit4-build/Picture-04-GEN-c01.blend --factory-startup -t 2 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- unit4-build/dump-gen-c01 gen 1-710 --look spec:unit4-build/spec/look.json > $W/checks/dump-c01-ne1.log 2>&1
rc=$?; say "dump c01 rc $rc"; [ $rc -eq 0 ] || exit 1
say "retime c01"
rm -f unit4-build/Picture-04-GEN-c01-retimed.blend
timeout 600 $B -b -t 2 unit4-build/Picture-04-GEN-c01.blend --python-exit-code 1 -P kit/retime_scene.py -- --pauses '[[119,-9],[1290,-3]]' --out unit4-build/Picture-04-GEN-c01-retimed.blend > $W/checks/retime-c01-ne1.log 2>&1
rc=$?; say "retime c01 rc $rc"; grep RETIME $W/checks/retime-c01-ne1.log; [ $rc -eq 0 ] || exit 1
say "SESSION DONE"
