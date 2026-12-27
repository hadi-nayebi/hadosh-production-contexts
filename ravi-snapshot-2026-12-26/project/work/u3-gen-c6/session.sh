#!/bin/bash
# U3-GEN-C6 Blender session: build c06 (3462-4084) from spec, dump 3432-4084 (chunk start -30, unit end).
# One Blender at a time: caller holds render-slot/blender.lock.
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
W=work/u3-gen-c6
OUT=unit3-build/Picture-03-GEN-c06.blend
DD=unit3-build/dump-gen-c06
say() { echo "== $(TZ=America/New_York date +%T) $*"; }
say "build c06 3462-4084"
timeout 900 $B -b --factory-startup -t 1 --python-exit-code 1 -P kit/build_unit.py -- unit3-build/spec $OUT --range 3462-4084 > $W/build-c06.log 2>&1
rc=$?; say "build c06 rc $rc"; [ $rc -eq 0 ] || exit 1
sha256sum $OUT
mkdir -p $DD
for f in unit3-build/dump/v6.*; do ln -f "$f" "$DD/$(basename "$f")"; done
say "dump c06 3432-4084"
timeout 900 $B -b $OUT --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $DD gen 3432-4084 --look spec:unit3-build/spec/look.json > $W/dump-c06.log 2>&1
rc=$?; say "dump c06 rc $rc"; [ $rc -eq 0 ] || exit 1
say "SESSION DONE"
