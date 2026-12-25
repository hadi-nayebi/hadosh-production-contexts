#!/bin/bash
# U1-GEN-EVALDUMP: ONE Ravi-admitted Blender session (4 sequential Blender processes, 1 thread each, read-only, never
# saves, no render) + plain-Python proofs between them. Reference proofs run FIRST and stop the session on failure.
# Ravi runs:  timeout 2400 flock -w 60 render-slot/blender.lock bash unit1-build/run_u1_gen_proof.sh
set -u
cd /home/hatch/workspace/projects/section-zero-blender
# SYS-CI-RUNNER: no Blender session unless kit CI passed on the kit code now on disk (SHA-256)
python3 kit/ci.py --require || { echo "REFUSED: run  python3 kit/ci.py  until PASS"; exit 3; }
B=/home/hatch/workspace/tools/blender-4.3.2/blender
D=unit1-build/proof/evaldump; mkdir -p $D
LOG=unit1-build/proof/gen-proof-session.log; : > $LOG
FIX1=unit1-final/Atelier-Ravi-FIX1.blend; GEN=unit1-final/Atelier-Ravi-GEN.blend
FIX1_SHA=e05a19d5a8e38df839c4c9251bd9b22fd865178642b93e2d11fdf72c44125a39
say() { echo "== $(date +%T) $*" | tee -a $LOG; }
die() { say "STOP: $*"; sha256sum $FIX1 $GEN | tee -a $LOG; echo "U1 GEN PROOF SESSION STOPPED" | tee -a $LOG; exit 1; }
mem() { echo "mem $(grep MemAvailable /proc/meminfo | tr -s ' ') | psi $(head -1 /proc/pressure/memory)" | tee -a $LOG; }
GATE=origin-grid/stability/motion_audit.py

sha256sum $FIX1 $GEN | tee -a $LOG
[ "$(sha256sum $FIX1 | cut -d' ' -f1)" = "$FIX1_SHA" ] || die "FIX1 hash is not the approved reference"
mem

say "1 Blender: gate dumps of the REFERENCE (FIX1), evaluated"
timeout 900 $B -b $FIX1 --factory-startup -t 1 --python-exit-code 1 --python $GATE -- --frame-spec u1 \
  --frame-out $D/fd-fix1.json --dump $D/wd-fix1.json --out $D/gate-fix1.json >> $LOG 2>&1
grep -E "GATE RESULT|eval mode" $LOG | tail -2
[ -s $D/fd-fix1.json ] && [ -s $D/wd-fix1.json ] || die "reference gate dumps missing"
mem

say "2 plain: gate must PASS the reference and FAIL 3 known-bads (W1, G0 stored keys, G0 not evaluated)"
python3 unit1-build/gate_ref_proof.py $D/fd-fix1.json $D/wd-fix1.json unit1-build/proof/gate-reference-proof.json 2>&1 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] || die "gate reference proof failed: no gate verdict on GEN"

say "3 Blender: render-state dump of the REFERENCE (FIX1), every frame"
timeout 900 $B -b $FIX1 --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $D fix1 >> $LOG 2>&1
grep "EVALDUMP OK fix1" $LOG || die "FIX1 dump failed (see log)"
mem

say "4 plain: compare must give 0 differences on fix1 vs fix1 and FAIL fix1-posing-as-GEN"
python3 unit1-build/compare_gen_fix1.py $D --reference-proof 2>&1 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] || die "compare reference proof failed: no compare verdict on GEN"

say "5 Blender: render-state dump of GEN, every frame"
timeout 900 $B -b $GEN --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $D gen >> $LOG 2>&1
grep "EVALDUMP OK gen" $LOG || die "GEN dump failed (see log)"
mem

say "6 plain: GEN vs FIX1, every object x frame, each difference mapped to an intended fix"
python3 unit1-build/compare_gen_fix1.py $D 2>&1 | tee -a $LOG
CMP=${PIPESTATUS[0]}

say "7 Blender: gate dumps of GEN, evaluated"
timeout 900 $B -b $GEN --factory-startup -t 1 --python-exit-code 1 --python $GATE -- --frame-spec u1 \
  --frame-out $D/fd-gen.json --dump $D/wd-gen.json --out $D/gate-gen.json >> $LOG 2>&1
[ -s $D/fd-gen.json ] && [ -s $D/wd-gen.json ] || die "GEN gate dumps missing"

say "8 plain: gate on GEN's dumps"
python3 unit1-build/gate_ref_proof.py $D/fd-gen.json $D/wd-gen.json unit1-build/proof/gate-gen-proof.json --target 2>&1 | tee -a $LOG
GT=${PIPESTATUS[0]}

sha256sum $FIX1 $GEN | tee -a $LOG
[ "$(sha256sum $FIX1 | cut -d' ' -f1)" = "$FIX1_SHA" ] || die "FIX1 CHANGED"
du -sh $D | tee -a $LOG
echo "RESULT compare=$([ $CMP -eq 0 ] && echo PASS || echo FAIL) gate=$([ $GT -eq 0 ] && echo PASS || echo FAIL)" | tee -a $LOG
echo "U1 GEN PROOF SESSION DONE" | tee -a $LOG
[ $CMP -eq 0 ] && [ $GT -eq 0 ]
