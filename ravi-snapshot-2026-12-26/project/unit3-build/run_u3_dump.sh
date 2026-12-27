#!/bin/bash
# U3-DUMP: ONE Ravi-admitted Blender session on the Unit 3 reference v6 (sequential Blender processes, 1 thread,
# read-only, never saves, no render) + plain-Python acceptance. Reuses the Unit 2 dump tooling unchanged
# (unit2-build/run_u2_dump.sh pattern): dump_build.py (build method), gen_proof_dump.py --look auto (evaluated
# state every frame), unit2-build/check_dump.py (acceptance). Adds: dump_build of v9 (read-only, for the v6-vs-v9
# diff) and dump_u3_extras.py (arrow scale keys + tether evidence for the staged checks).
# U3-DUMP-EXTRAS-2 adds: sdna_u3.py (plain, before Blender: exact stored rotations, base mesh bbox, tray
# triangles, sequencer strips + volume fades, declared scene flags), dump_u3_geometry.py (Blender: same facts +
# evaluated mesh bbox) and compare_extras2.py (both readers + dump_build must agree, else STOP).
# Run: cd ~/workspace/projects/section-zero-blender && timeout 2400 flock -n render-slot/blender.lock bash unit3-build/run_u3_dump.sh
set -u
cd /home/hatch/workspace/projects/section-zero-blender
# Hadi 2026-12-25 18:32 ("Yes, apply all five changes", change 1): only film checks may block Blender.
# This session is read-only (hash-checked before/after, never saves), so whole-repo CI reports but never gates it.
# Film gates kept below: v6/v9 hashes, check_dump self-test, extras agreement gate, check_dump acceptance.
B=/home/hatch/workspace/tools/blender-4.3.2/blender
O=unit3-ravi-v3/work/project/opening
REF=$O/Picture-03-Ravi-v6.blend; V9=$O/Picture-03-Ravi-v9.blend
REF_SHA=a61a5be80de42cdcf7fe87afacce37402bce094fe0b8551ccb2f9c2fd44a3c7a
V9_SHA=dbae361097c9af5c50d64c4651318475cdaf4590bb29e547186f85318747d9ea
D=unit3-build/dump; mkdir -p $D unit3-build/proof
LOG=unit3-build/proof/u3-dump-session.log; : > $LOG
say() { echo "== $(date +%T) $*" | tee -a $LOG; }
die() { say "STOP: $*"; sha256sum $REF $V9 | tee -a $LOG; echo "U3 DUMP SESSION STOPPED" | tee -a $LOG; exit 1; }
hashes_ok() { [ "$(sha256sum $REF | cut -d' ' -f1)" = "$REF_SHA" ] && [ "$(sha256sum $V9 | cut -d' ' -f1)" = "$V9_SHA" ]; }
sha256sum $REF $V9 | tee -a $LOG; hashes_ok || die "v6/v9 hash is not the recorded one"
say "0 plain: check_dump self-test"
python3 unit2-build/check_dump.py --selftest 2>&1 | tail -2 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] || die "check_dump self-test failed"
say "0b plain: SDNA extras (rotation, geometry, tray surface, sequencer, scene flags) v6"
python3 unit3-build/test_dump_extras2.py 2>&1 | tail -2 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] || die "extras2 self-test failed"
python3 unit3-build/sdna_u3.py $REF $D/sdna-v6.json --surface "B008 | Tray • fluted stoneware" 2>&1 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] && [ -s $D/sdna-v6.json ] || die "SDNA extras failed"
python3 unit3-build/compare_extras2.py --sdna-only $D/sdna-v6.json --frames 4084 2>&1 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] || die "SDNA extras not accepted"
python3 unit3-build/sdna_u3.py --census $REF $D/deps-v6.json unit3-build/sdna_u3.py unit2-build/blendread.py unit3-build/dump_u3_geometry.py unit3-build/compare_extras2.py unit1-inventory/inv_method/dump_build.py 2>&1 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] && [ -s $D/deps-v6.json ] || die "dependency census failed"
say "1 Blender: build-method dump v6"
timeout 300 $B -b $REF --factory-startup -t 1 --python-exit-code 1 -P unit1-inventory/inv_method/dump_build.py -- $D/dump-v6.json >> $LOG 2>&1
[ -s $D/dump-v6.json ] || die "v6 build-method dump missing"
say "2 Blender: build-method dump v9 (read-only, diff only)"
timeout 300 $B -b $V9 --factory-startup -t 1 --python-exit-code 1 -P unit1-inventory/inv_method/dump_build.py -- $D/dump-v9.json >> $LOG 2>&1
[ -s $D/dump-v9.json ] || die "v9 build-method dump missing"
say "3 Blender: extras (arrow scale keys, tether evidence) v6"
timeout 600 $B -b $REF --factory-startup -t 1 --python-exit-code 1 -P unit3-build/dump_u3_extras.py -- $D/extras-v6.json >> $LOG 2>&1
grep -q "EXTRAS OK" $LOG || die "extras failed"
say "3b Blender: geometry/rotation/sequencer dump v6 (evaluated mesh bbox)"
timeout 600 $B -b $REF --factory-startup -t 1 --python-exit-code 1 -P unit3-build/dump_u3_geometry.py -- $D/geom-v6.json --surface "B008 | Tray • fluted stoneware" >> $LOG 2>&1
grep -q "GEOM OK" $LOG && [ -s $D/geom-v6.json ] || die "geometry dump failed"
say "4 Blender: evaluated render-state dump v6, every frame"
timeout 3000 $B -b $REF --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $D v6 --look auto >> $LOG 2>&1
RC=$?; [ $RC -eq 0 ] && grep -q "EVALDUMP OK v6" $LOG || die "evaluated dump failed rc=$RC"
say "5 plain: accept"
python3 unit2-build/check_dump.py $D v6 --frames 4084 --sha $REF_SHA --inv $D/dump-v6.json 2>&1 | tee -a $LOG
CK=${PIPESTATUS[0]}
say "5b plain: extras2 agreement (SDNA vs Blender geometry dump vs dump_build); after the Blender work so a disagreement is named in RESULT without losing the session"
python3 unit3-build/compare_extras2.py $D/sdna-v6.json $D/geom-v6.json $D/dump-v6.json $D/extras2-agree.json 2>&1 | tee -a $LOG
EX=${PIPESTATUS[0]}
sha256sum $REF $V9 | tee -a $LOG; hashes_ok || die "REFERENCE CHANGED"
du -sh $D | tee -a $LOG
echo "RESULT check=$([ $CK -eq 0 ] && echo PASS || echo FAIL) extras2=$([ $EX -eq 0 ] && echo PASS || echo FAIL)" | tee -a $LOG
echo "U3 DUMP SESSION DONE" | tee -a $LOG
[ $CK -eq 0 ] && [ $EX -eq 0 ]
