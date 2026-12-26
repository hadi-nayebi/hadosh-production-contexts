#!/bin/bash
# INV-U1-RECHECK: re-list the GENERATED Unit 1 file. Ravi admits it to the Blender slot; workers never run it.
# From the project root:
#   timeout 600 flock -w 60 render-slot/blender.lock bash unit1-inventory/recheck_gen/run_recheck.sh
# One Blender process, 1 thread, read-only (no save, no render), 400 s cap. Then the plain-Python re-list.
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
D=unit1-inventory/recheck_gen
GEN=unit1-final/Atelier-Ravi-GEN.blend
LOG=$D/recheck-session.log; : > $LOG

# preconditions: GEN exists and its build finished with BUILD OK + SAVED
[ -f "$GEN" ] || { echo "REFUSED: $GEN not built yet" | tee -a $LOG; exit 2; }
grep -q "BUILD OK" unit1-build/proof/gen-build.log && grep -q "SAVED" unit1-build/proof/gen-build.log \
  || { echo "REFUSED: gen-build.log has no BUILD OK / SAVED" | tee -a $LOG; exit 2; }

sha256sum unit1-final/Atelier-Ravi-FINAL.blend unit1-final/Atelier-Ravi-FIX1.blend $GEN > $D/sha-before.txt
cat $D/sha-before.txt >> $LOG

echo "== $(date +%H:%M:%S) dump GEN (read-only)" | tee -a $LOG
timeout 400 $B -b $GEN --factory-startup -t 1 --python-exit-code 1 -P $D/dump_gen.py -- $D/dump-GEN.json >> $LOG 2>&1
RC=$?
grep -E "INV DUMP OK|GEN DUMP OK|Error|Traceback" $LOG | tail -5

sha256sum unit1-final/Atelier-Ravi-FINAL.blend unit1-final/Atelier-Ravi-FIX1.blend $GEN > $D/sha-after.txt
if cmp -s $D/sha-before.txt $D/sha-after.txt; then echo "REFERENCE FILES UNCHANGED" | tee -a $LOG
else echo "REFERENCE FILES CHANGED - STOP" | tee -a $LOG; exit 3; fi
[ $RC = 0 ] || { echo "GEN DUMP FAILED rc=$RC" | tee -a $LOG; exit $RC; }

echo "== $(date +%H:%M:%S) re-list (plain Python)" | tee -a $LOG
python3 $D/recheck.py --dump $D/dump-GEN.json 2>&1 | tee -a $LOG
exit ${PIPESTATUS[0]}
