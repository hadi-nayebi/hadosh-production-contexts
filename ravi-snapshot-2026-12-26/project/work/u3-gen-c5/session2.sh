#!/bin/bash
# U3-GEN-C5 session 2: photo apply --kind draft, re-dump from applied blend.
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
W=work/u3-gen-c5
OUT=unit3-build/Picture-03-GEN-c05.blend
DD=unit3-build/dump-gen-c05
say() { echo "== $(TZ=America/New_York date +%T) $*"; }
say "photo apply draft"
timeout 600 $B -b $OUT --factory-startup -t 2 --python-exit-code 1 -P kit/photo_apply.py -- apply --spec unit3-build/spec/photo.json --kind draft > $W/apply.log 2>&1
rc=$?; say "apply rc $rc"; [ $rc -eq 0 ] || exit 1
sha256sum $OUT | tee $W/blend-applied.sha
say "re-dump c05 2919-3491 from applied blend"
timeout 900 $B -b $OUT --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $DD gen 2919-3491 --look spec:unit3-build/spec/look.json > $W/dump-c05-2.log 2>&1
rc=$?; say "re-dump rc $rc"; [ $rc -eq 0 ] || exit 1
say "SESSION2 DONE"
