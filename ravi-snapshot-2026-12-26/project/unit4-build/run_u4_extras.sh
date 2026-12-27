#!/bin/bash
# U4-DUMP-EXTRAS: Unit 4 extras/geometry agreement, adapted from unit3-build/run_u3_dump.sh
# extras steps (U3-DUMP-EXTRAS-2). The readers are generic and parameterised, so no reader is
# copied: unit3-build/sdna_u3.py (plain Python: exact stored rotations, base mesh bbox, tray
# triangles, sequencer strips + volume fades, declared scene flags), unit3-build/dump_u3_extras.py
# (Blender: arrow scale keys + tether evidence), unit3-build/dump_u3_geometry.py (Blender: same
# facts as SDNA + evaluated mesh bbox) and unit3-build/compare_extras2.py (both readers +
# dump_build must agree, else STOP by name). Needed before Unit 4 spec fill.
# Reference: unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend (U4-DUMP-PREP;
# 1962 frames, SHA e6ecc3aa...4901), read-only, never saves, no render. Tray surface named from
# the accepted inventory unit4-build/dump/dump-v3.json: the only tray MESH is
# "B008 | Tray • fluted stoneware" (560 verts / 522 faces, visible); "B008 | Tray • drop" is its
# EMPTY parent. Same surface name as Unit 3.
# Story order: the Z axis is first introduced in Unit 4; nothing on screen changes in this job.
# The 10 unreadable channels (NaN f1865-1962, work/u4-dump-accept) are not read here: extras
# records evaluated matrices of arrow/tether objects only, geometry/SDNA read stored data.
# Run: cd ~/workspace/projects/section-zero-blender && bash unit4-build/run_u4_extras.sh
# Plain steps run outside the lock; the two Blender processes run sequentially inside ONE
# render-slot/blender.lock hold (flock -w 600: a bounded wait, Unit 3 work ahead of us wins;
# on timeout the session STOPs by name instead of queueing forever).
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
REF=unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend
REF_SHA=e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901
FRAMES=1962
SURFACE="B008 | Tray • fluted stoneware"
D=unit4-build/dump; mkdir -p $D unit4-build/proof
LOG=unit4-build/proof/u4-extras-session.log; : > $LOG
say() { echo "== $(date +%T) $*" | tee -a $LOG; }
die() { say "STOP: $*"; sha256sum $REF | tee -a $LOG; echo "U4 EXTRAS SESSION STOPPED" | tee -a $LOG; exit 1; }
hash_ok() { [ "$(sha256sum $REF | cut -d' ' -f1)" = "$REF_SHA" ]; }
sha256sum $REF | tee -a $LOG; hash_ok || die "reference hash is not the recorded one"
say "0 plain: extras2 self-test"
python3 unit3-build/test_dump_extras2.py 2>&1 | tail -2 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] || die "extras2 self-test failed"
say "0b plain: SDNA extras (rotation, geometry, tray surface, sequencer, scene flags) v3"
python3 unit3-build/sdna_u3.py $REF $D/sdna-v3.json --surface "$SURFACE" 2>&1 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] && [ -s $D/sdna-v3.json ] || die "SDNA extras failed"
python3 unit3-build/compare_extras2.py --sdna-only $D/sdna-v3.json --frames $FRAMES 2>&1 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] || die "SDNA extras not accepted"
python3 unit3-build/sdna_u3.py --census $REF $D/deps-v3.json unit3-build/sdna_u3.py unit2-build/blendread.py unit3-build/dump_u3_geometry.py unit3-build/dump_u3_extras.py unit3-build/compare_extras2.py unit1-inventory/inv_method/dump_build.py 2>&1 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] && [ -s $D/deps-v3.json ] || die "dependency census failed"
say "1 Blender session under blender.lock: extras (arrow scale keys, tether evidence) v3, then geometry v3"
# Timeouts are the Unit 3 session's (600 s each); Unit 4 is smaller (1962 frames, 1376 objects
# vs 4084 / 1766), so they are at least 2x the scaled expectation, never the estimate itself.
flock -w 600 render-slot/blender.lock bash -c '
  set -u
  B=/home/hatch/workspace/tools/blender-4.3.2/blender
  REF=unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend
  D=unit4-build/dump
  timeout 600 $B -b $REF --factory-startup -t 1 --python-exit-code 1 -P unit3-build/dump_u3_extras.py -- $D/extras-v3.json || exit 11
  timeout 600 $B -b $REF --factory-startup -t 1 --python-exit-code 1 -P unit3-build/dump_u3_geometry.py -- $D/geom-v3.json --surface "B008 | Tray • fluted stoneware" || exit 12
' >> $LOG 2>&1
RC=$?
[ $RC -eq 0 ] || die "Blender extras/geometry session failed rc=$RC (11=extras, 12=geometry, other=lock wait timeout)"
grep -q "EXTRAS OK" $LOG || die "extras failed"
grep -q "GEOM OK" $LOG && [ -s $D/geom-v3.json ] || die "geometry dump failed"
say "2 plain: extras2 agreement (SDNA vs Blender geometry dump vs dump_build)"
python3 unit3-build/compare_extras2.py $D/sdna-v3.json $D/geom-v3.json $D/dump-v3.json $D/extras2-agree.json 2>&1 | tee -a $LOG
EX=${PIPESTATUS[0]}
sha256sum $REF | tee -a $LOG; hash_ok || die "REFERENCE CHANGED"
rm -f $D/scratch/*.raw; rmdir $D/scratch 2>/dev/null || true
du -sh $D | tee -a $LOG
echo "RESULT extras2=$([ $EX -eq 0 ] && echo PASS || echo FAIL)" | tee -a $LOG
echo "U4 EXTRAS SESSION DONE" | tee -a $LOG
[ $EX -eq 0 ]
