#!/bin/bash
# U3-REBIND-C02-BEAD: build c02 + dump, one Blender session at a time.
# Queues on render-slot/blender.lock behind the c01 rebind (bounded wait).
set -u
cd /home/hatch/workspace/projects/section-zero-blender || exit 2
B=/home/hatch/workspace/tools/blender-4.3.2/blender
W=work/u3-rebind-c02-bead
OUT=unit3-build/Picture-03-GEN-c02.blend
DD=unit3-build/dump-gen-c02
say() { echo "== $(TZ=America/New_York date +%T) $*"; }
exec 9>render-slot/blender.lock
say "waiting for blender.lock (bounded 1800s)"
flock -w 1800 9 || { say "SLOT WAIT TIMEOUT"; exit 3; }
say "slot taken; build c02 843-1302"
timeout 900 $B -b --factory-startup -t 1 --python-exit-code 1 -P kit/build_unit.py -- unit3-build/spec $OUT --range 843-1302 > $W/build-c02.log 2>&1
rc=$?; say "build c02 rc $rc"; [ $rc -eq 0 ] || exit 1
sha256sum $OUT
mkdir -p $DD
for f in unit3-build/dump/v6.*; do ln -f "$f" "$DD/$(basename "$f")"; done
say "dump c02 813-1330"
timeout 900 $B -b $OUT --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $DD gen 813-1330 --look spec:unit3-build/spec/look.json > $W/dump-c02.log 2>&1
rc=$?; say "dump c02 rc $rc"; [ $rc -eq 0 ] || exit 1
say "SESSION DONE"
