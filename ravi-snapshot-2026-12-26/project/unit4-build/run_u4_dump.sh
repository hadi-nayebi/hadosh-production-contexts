#!/bin/bash
# U4-DUMP-PREP: ONE Ravi-admitted Blender session on the Unit 4 reference (sequential Blender processes,
# 1 thread, read-only, never saves, no render) + plain-Python acceptance. Adapted from
# unit3-build/run_u3_dump.sh (accepted pattern): dump_build.py (build method), gen_proof_dump.py
# --look auto (evaluated state every frame), unit2-build/check_dump.py (acceptance).
# Reference identification (U4-DUMP-PREP, Dec 26 2026): the Unit 4 video Hadi watched in the joined
# Units 1-6 is unit4-ravi-v2/deliver/Unit-04-Ravi-v3.mp4 (watch-all/versions.json, Dec 24 00:25;
# 1962 frames), rendered by unit4-ravi-v2/render-v3/render_segs.sh from
# unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend. Blend SHA e6ecc3aa...4901 and mp4 SHA
# 8774e1c8...67ea match unit4-ravi-v2/CHANGES.md section (8). Later blends are NOT the reference:
# v4/v4c/v5 rendered after the watch, v6/v7 (Dec 25) never delivered in the joined film.
# Story order: the Z axis is first introduced in Unit 4 ("We need a third number, pointing straight
# up from the tray"); nothing on screen changes in this job.
# U3-specific extras (dump_u3_extras/geometry, sdna tray surface, compare_extras2) are not copied:
# they name Unit 3 objects. A Unit 4 extras job is registered separately if staged checks need them.
# Run: cd ~/workspace/projects/section-zero-blender && timeout 2400 flock -n render-slot/blender.lock bash unit4-build/run_u4_dump.sh
set -u
cd /home/hatch/workspace/projects/section-zero-blender
# Hadi 2026-12-25 18:32 change 1: only film checks may block Blender. This session is read-only
# (hash-checked before/after, never saves), so whole-repo CI reports but never gates it.
# Film gates kept below: reference hash, check_dump self-test, check_dump acceptance.
B=/home/hatch/workspace/tools/blender-4.3.2/blender
REF=unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend
REF_SHA=e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901
FRAMES=1962
D=unit4-build/dump; mkdir -p $D unit4-build/proof
LOG=unit4-build/proof/u4-dump-session.log; : > $LOG
say() { echo "== $(date +%T) $*" | tee -a $LOG; }
die() { say "STOP: $*"; sha256sum $REF | tee -a $LOG; echo "U4 DUMP SESSION STOPPED" | tee -a $LOG; exit 1; }
hash_ok() { [ "$(sha256sum $REF | cut -d' ' -f1)" = "$REF_SHA" ]; }
sha256sum $REF | tee -a $LOG; hash_ok || die "reference hash is not the recorded one"
say "0 plain: check_dump self-test"
python3 unit2-build/check_dump.py --selftest 2>&1 | tail -2 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] || die "check_dump self-test failed"
# Timeouts are 2x the measured Unit 3 rates scaled to this scene, never the estimate itself:
# build dump measured 18 s on U3 v6 (4084 f) -> 120 s; evaluated dump measured 1496.6 s for
# 4084 frames / 1766 keys (unit3-build/dump/v6.json seconds) = 0.366 s/frame; Unit 4 has
# 1962 frames / 1376 objects, scaled estimate ~560 s -> timeout 1200 s.
say "1 Blender: build-method dump v3"
timeout 120 $B -b $REF --factory-startup -t 1 --python-exit-code 1 -P unit1-inventory/inv_method/dump_build.py -- $D/dump-v3.json >> $LOG 2>&1
[ -s $D/dump-v3.json ] || die "v3 build-method dump missing"
say "2 Blender: evaluated render-state dump v3, every frame"
timeout 1200 $B -b $REF --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $D v3 --look auto >> $LOG 2>&1
RC=$?; [ $RC -eq 0 ] && grep -q "EVALDUMP OK v3" $LOG || die "evaluated dump failed rc=$RC"
say "3 plain: accept"
# U4-DUMP-ACCEPT: 45 Clear copies under constant Mix Fac 0 (proven from inventory detail record)
# + 10 unreadable channels NaN f1865-1962 (named waiver, judged against ch.f32).
python3 unit2-build/check_dump.py $D v3 --frames $FRAMES --sha $REF_SHA --inv $D/dump-v3.json \
  --exclude-clear-copies 45 --allow-unreadable 10 2>&1 | tee -a $LOG
CK=${PIPESTATUS[0]}
sha256sum $REF | tee -a $LOG; hash_ok || die "REFERENCE CHANGED"
du -sh $D | tee -a $LOG
echo "RESULT check=$([ $CK -eq 0 ] && echo PASS || echo FAIL)" | tee -a $LOG
echo "U4 DUMP SESSION DONE" | tee -a $LOG
[ $CK -eq 0 ]
