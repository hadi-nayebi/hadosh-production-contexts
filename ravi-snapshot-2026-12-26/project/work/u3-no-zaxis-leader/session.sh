#!/bin/bash
# U3-NO-ZAXIS-LEADER Blender session (Hadi Dec 26 2026 01:02/01:05): rebuild c01+c02 GEN with z_axis false and no
# galleon leader, dump each chunk +-30, compare vs v6. One Blender at a time: caller holds render-slot/blender.lock.
# Run: cd ~/workspace/projects/section-zero-blender && flock -n render-slot/blender.lock bash work/u3-no-zaxis-leader/session.sh
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
W=work/u3-no-zaxis-leader
say() { echo "== $(TZ=America/New_York date +%T) $*"; }
for C in c01 c02; do
  if [ $C = c01 ]; then R=1-842; D0=1; D1=842; DD=unit3-build/dump-gen; else R=843-1300; D0=813; D1=1330; DD=unit3-build/dump-gen-c02; fi
  OUT=unit3-build/Picture-03-GEN-$C.blend
  cp -p $OUT $W/backup/Picture-03-GEN-$C.blend.before
  say "build $C $R"
  timeout 900 $B -b --factory-startup -t 1 --python-exit-code 1 -P kit/build_unit.py -- unit3-build/spec $OUT --range $R > $W/build-$C.log 2>&1
  rc=$?; say "build $C rc $rc"; [ $rc -eq 0 ] || exit 1
  sha256sum $OUT
  mkdir -p $W/olddump-$C && cp -p $DD/gen.* $W/olddump-$C/
  say "dump $C $D0-$D1"
  timeout 900 $B -b $OUT --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $DD gen $D0-$D1 --look spec:unit3-build/spec/look.json > $W/dump-$C.log 2>&1
  rc=$?; say "dump $C rc $rc"; [ $rc -eq 0 ] || exit 1
done
say "SESSION DONE"
