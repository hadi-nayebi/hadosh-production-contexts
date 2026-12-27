#!/bin/bash
# U3-GEN-C3 Blender session: build c03 (1303-2188) from spec, dump 1273-2218 (range +-30).
# One Blender at a time: caller holds render-slot/blender.lock.
# Run: cd ~/workspace/projects/section-zero-blender && flock -w 900 render-slot/blender.lock bash work/u3-gen-c3/session.sh
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
W=work/u3-gen-c3
OUT=unit3-build/Picture-03-GEN-c03.blend
DD=unit3-build/dump-gen-c03
say() { echo "== $(TZ=America/New_York date +%T) $*"; }
say "build c03 1303-2188"
timeout 900 $B -b --factory-startup -t 1 --python-exit-code 1 -P kit/build_unit.py -- unit3-build/spec $OUT --range 1303-2188 > $W/build-c03.log 2>&1
rc=$?; say "build c03 rc $rc"; [ $rc -eq 0 ] || exit 1
sha256sum $OUT
mkdir -p $DD
for f in unit3-build/dump/v6.*; do ln -f "$f" "$DD/$(basename "$f")"; done
say "dump c03 1273-2218"
timeout 900 $B -b $OUT --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $DD gen 1273-2218 --look spec:unit3-build/spec/look.json > $W/dump-c03.log 2>&1
rc=$?; say "dump c03 rc $rc"; [ $rc -eq 0 ] || exit 1
say "SESSION DONE"
