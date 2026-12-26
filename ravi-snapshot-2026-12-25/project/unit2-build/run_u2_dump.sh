#!/bin/bash
# INV-U2-DUMP: ONE Ravi-admitted Blender session on the Unit 2 reference (2 sequential Blender processes, 1 thread each,
# read-only, never saves, no render) + plain-Python acceptance. Reuses the Unit 1 patterns unchanged:
#   1. unit1-inventory/inv_method/dump_build.py   -> build-method dump (objects, data, materials, libraries, collections,
#      parents, constraints, modifiers, drivers, NLA, shape keys, every F-curve)          [INV-U1 pattern]
#   2. unit1-build/gen_proof_dump.py --look auto  -> evaluated render state every frame 1-2748, provenance
#      eval_mode=depsgraph / not_evaluated, look channels discovered from the file's own animated node trees [U1-GEN-EVALDUMP]
#   3. unit2-build/check_dump.py                  -> plain-Python acceptance (self-tested on Unit 1 dumps first)
# Reference hash asserted before and after; FINAL hash asserted unchanged too.
# Ravi runs (after the Unit 1 render releases the slot):
#   cd ~/workspace/projects/section-zero-blender && timeout 1500 flock -w 60 render-slot/blender.lock bash unit2-build/run_u2_dump.sh
set -u
cd /home/hatch/workspace/projects/section-zero-blender
# SYS-CI-RUNNER: no Blender session unless kit CI passed on the kit code now on disk (SHA-256)
python3 kit/ci.py --require || { echo "REFUSED: run  python3 kit/ci.py  until PASS"; exit 3; }
B=/home/hatch/workspace/tools/blender-4.3.2/blender
REF=unit2-ravi-v1/work/project/opening/Picture-02-FIX1.blend
FIN=unit2-ravi-v1/work/project/opening/Picture-02-FINAL.blend
REF_SHA=c4b010e9f017fc9079c18d8abdc0609f1ec9ce26eaf5ba61e5057a8ea78500ce
FIN_SHA=5fb0ff2d50c10cf306f390053c3e82077cb2b3b774b6ebc866d5f7e568bbca79
D=unit2-build/dump; mkdir -p $D
LOG=unit2-build/proof/u2-dump-session.log; mkdir -p unit2-build/proof; : > $LOG
say() { echo "== $(date +%T) $*" | tee -a $LOG; }
die() { say "STOP: $*"; sha256sum $REF $FIN | tee -a $LOG; echo "U2 DUMP SESSION STOPPED" | tee -a $LOG; exit 1; }
mem() { echo "mem $(grep MemAvailable /proc/meminfo | tr -s ' ') | psi $(head -1 /proc/pressure/memory)" | tee -a $LOG; }
hashes_ok() { [ "$(sha256sum $REF | cut -d' ' -f1)" = "$REF_SHA" ] && [ "$(sha256sum $FIN | cut -d' ' -f1)" = "$FIN_SHA" ]; }

sha256sum $REF $FIN | tee -a $LOG
hashes_ok || die "reference/FINAL hash is not the recorded one"
df -h /tmp . | tee -a $LOG
mem

say "0 plain: dump acceptance must PASS Unit 1's reference dump + proven Clear copy, FAIL every known-bad (37/37 incl. Fac drivers/NLA/held-ends, U2-DUMP-ACCEPT-3), write the boundary"
python3 unit2-build/check_dump.py --selftest 2>&1 | tee -a $LOG
[ ${PIPESTATUS[0]} -eq 0 ] || die "check_dump self-test failed: fix the CHECK first"

say "1 Blender: build-method dump of the reference (INV-U1 pattern)"
timeout 300 $B -b $REF --factory-startup -t 1 --python-exit-code 1 \
  -P unit1-inventory/inv_method/dump_build.py -- $D/dump-FIX1.json >> $LOG 2>&1
[ -s $D/dump-FIX1.json ] || die "build-method dump missing (see log)"
mem

say "2 Blender: evaluated render-state dump of the reference, every frame (prints progress every 100 f)"
timeout 1080 $B -b $REF --factory-startup -t 1 --python-exit-code 1 \
  -P unit1-build/gen_proof_dump.py -- $D fix1 --look auto >> $LOG 2>&1
RC=$?
# grep -q: no output, so it cannot collide with a caller redirecting this script's stdout into $LOG
# (U2-DUMP-ACCEPT: plain grep read $LOG while writing matches to it -> "input file is also the output", rc 2)
[ $RC -eq 0 ] && grep -q "EVALDUMP OK fix1" $LOG || die "evaluated dump failed rc=$RC (see log)"
mem

say "3 plain: accept the dump"
# 297 Clear-plate copies are excluded from view layer 'ViewLayer' only (dissolve.py L23); they RENDER in the
# second enabled layer 'Under the prints', which the compositor mixes in by the keyed Mix Fac. The evaluated dump
# covers 'ViewLayer' only. check_dump.py proves the copy class + exact two-layer/Mix shape from the inventory dump
# and writes the Fac change intervals to dump/fix1-acceptance.json as OUT-OF-DUMP frames (boundary, not a pass);
# U2-COMPARE treats those frames as intended differences against the measured fade curve.
python3 unit2-build/check_dump.py $D fix1 --frames 2748 --sha $REF_SHA --inv $D/dump-FIX1.json \
  --exclude-clear-copies 297 2>&1 | tee -a $LOG
CK=${PIPESTATUS[0]}

sha256sum $REF $FIN | tee -a $LOG
hashes_ok || die "REFERENCE OR FINAL CHANGED"
du -sh $D | tee -a $LOG
echo "RESULT check=$([ $CK -eq 0 ] && echo PASS || echo FAIL)" | tee -a $LOG
echo "U2 DUMP SESSION DONE" | tee -a $LOG
[ $CK -eq 0 ]
