#!/bin/bash
# U4-GEN-C1 Blender session: build c01 (1-680) from unit4-build/spec, dump 1-710 (range +30).
# Pattern copied from work/u3-gen-c3/session.sh. Caller holds render-slot/blender.lock.
# Run: cd ~/workspace/projects/section-zero-blender && flock -w 900 render-slot/blender.lock bash work/u4-gen-c1/session.sh
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
W=work/u4-gen-c1
OUT=unit4-build/Picture-04-GEN-c01.blend
DD=unit4-build/dump-gen-c01
say() { echo "== $(TZ=America/New_York date +%T) $*"; }
say "build c01 1-680"
timeout 900 $B -b --factory-startup -t 2 --python-exit-code 1 -P kit/build_unit.py -- unit4-build/spec $OUT --range 1-680 > $W/build-c01.log 2>&1
rc=$?; say "build c01 rc $rc"; [ $rc -eq 0 ] || exit 1
sha256sum $OUT
mkdir -p $DD
for f in unit4-build/dump/v3.*; do ln -f "$f" "$DD/$(basename "$f")"; done
say "dump c01 1-710"
timeout 900 $B -b $OUT --factory-startup -t 2 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $DD gen 1-710 --look spec:unit4-build/spec/look.json > $W/dump-c01.log 2>&1
rc=$?; say "dump c01 rc $rc"; [ $rc -eq 0 ] || exit 1
say "SESSION DONE"
