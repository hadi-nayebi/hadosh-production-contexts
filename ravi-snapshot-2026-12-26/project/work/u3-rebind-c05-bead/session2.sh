#!/bin/bash
# U3-REBIND-C05-BEAD session 2: photo apply --kind draft, re-dump from applied blend.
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
say "slot taken; photo apply draft"
timeout 600 $B -b $OUT --factory-startup -t 2 --python-exit-code 1 -P kit/photo_apply.py -- apply --spec unit3-build/spec/photo.json --kind draft > $W/apply.log 2>&1
rc=$?; say "apply rc $rc"; [ $rc -eq 0 ] || exit 1
sha256sum $OUT | tee $W/blend-applied.sha
say "re-dump c05 2919-3491 from applied blend"
timeout 900 $B -b $OUT --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $DD gen 2919-3491 --look spec:unit3-build/spec/look.json > $W/dump-c05-2.log 2>&1
rc=$?; say "re-dump rc $rc"; [ $rc -eq 0 ] || exit 1
say "SESSION2 DONE"
