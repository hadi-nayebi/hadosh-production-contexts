#!/bin/bash
# U1-SCENE-FROM-CODE session 1 (extract prop library + smoke test). Ravi runs it under the slot lock:
#   flock -w 60 render-slot/blender.lock unit1-build/run_session1.sh
# Two sequential Blender processes, 1 thread, no render, bounded timeouts. FIX1 is read, never written.
set -e
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
P=unit1-build/proof; mkdir -p $P unit1-build/assets
LOG=$P/session1.log; : > $LOG
H0=$(sha256sum unit1-final/Atelier-Ravi-FIX1.blend unit1-final/Atelier-Ravi-FINAL.blend)
echo "== $(date +%T) A extract" | tee -a $LOG
timeout 300 $B -b unit1-final/Atelier-Ravi-FIX1.blend --factory-startup -t 1 --python-exit-code 1 \
  -P unit1-build/session1_extract.py >> $LOG 2>&1 || { echo "EXTRACT FAILED"; tail -30 $LOG; exit 1; }
grep -E "SESSION1 4b|SESSION1 EXTRACT OK" $LOG
echo "== $(date +%T) B smoke" | tee -a $LOG
timeout 300 $B -b --factory-startup -t 1 --python-exit-code 1 -P unit1-build/session1_smoke.py >> $LOG 2>&1 || true
grep -E "^S[1-5] |^  S[1-5]|SESSION1 SMOKE" $LOG
H1=$(sha256sum unit1-final/Atelier-Ravi-FIX1.blend unit1-final/Atelier-Ravi-FINAL.blend)
[ "$H0" == "$H1" ] && echo "REFERENCE FILES UNCHANGED" | tee -a $LOG || { echo "REFERENCE FILE CHANGED"; exit 2; }
echo "== $(date +%T) done" | tee -a $LOG
grep -q "SESSION1 SMOKE OK" $LOG
