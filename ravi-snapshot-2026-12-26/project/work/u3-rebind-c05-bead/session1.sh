#!/bin/bash
# U3-REBIND-C05-BEAD session 1: build c05 (2949-3461), dump 2919-3491, photo re-expose.
# Queues on render-slot/blender.lock behind sibling rebinds (bounded wait).
set -u
cd /home/hatch/workspace/projects/section-zero-blender || exit 2
B=/home/hatch/workspace/tools/blender-4.3.2/blender
W=work/u3-rebind-c05-bead
OUT=unit3-build/Picture-03-GEN-c05.blend
DD=unit3-build/dump-gen-c05
say() { echo "== $(TZ=America/New_York date +%T) $*"; }
exec 9>render-slot/blender.lock
say "waiting for blender.lock (bounded 1800s)"
flock -w 1800 9 || { say "SLOT WAIT TIMEOUT"; exit 3; }
say "slot taken; build c05 2949-3461"
timeout 900 $B -b --factory-startup -t 1 --python-exit-code 1 -P kit/build_unit.py -- unit3-build/spec $OUT --range 2949-3461 > $W/build-c05.log 2>&1
rc=$?; say "build c05 rc $rc"; [ $rc -eq 0 ] || exit 1
sha256sum $OUT | tee $W/blend-pre-apply.sha
mkdir -p $DD
for f in unit3-build/dump/v6.*; do ln -f "$f" "$DD/$(basename "$f")"; done
say "dump c05 2919-3491"
timeout 900 $B -b $OUT --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $DD gen 2919-3491 --look spec:unit3-build/spec/look.json > $W/dump-c05-1.log 2>&1
rc=$?; say "dump c05 rc $rc"; [ $rc -eq 0 ] || exit 1
say "photo re-expose"
timeout 900 $B -b $OUT --factory-startup -t 2 --python-exit-code 1 -P unit3-build/photo_reexpose.py -- --out-dir work/u3-photo-reexpose > $W/reexpose.log 2>&1
rc=$?; say "re-expose rc $rc"; [ $rc -eq 0 ] || exit 1
sha256sum $OUT
say "SESSION1 DONE"
