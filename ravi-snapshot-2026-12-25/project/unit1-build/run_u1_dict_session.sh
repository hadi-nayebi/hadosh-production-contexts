#!/bin/bash
# U1-DICT-LIB: ONE Ravi-admitted Blender session (2 sequential processes, 1 thread, bounded, no render, no save of FIX1).
# Ravi runs:  timeout 660 flock -w 60 render-slot/blender.lock bash unit1-build/run_u1_dict_session.sh
set -e
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
LOG=unit1-build/proof/dict-session.log; : > $LOG
sha256sum unit1-final/Atelier-Ravi-FIX1.blend | tee -a $LOG
echo "== $(date +%T) 1 build kit/assets/dictionary.blend (asserts before save)" | tee -a $LOG
timeout 300 $B -b unit1-final/Atelier-Ravi-FIX1.blend --factory-startup -t 1 --python-exit-code 1 \
  -P unit1-build/build_dictionary.py >> $LOG 2>&1
grep -E "TRUTH vs dumps|VERIFY|PROBE|DICT LIB" $LOG | tee /dev/stderr
echo "== $(date +%T) 2 link + override proof in empty scene" | tee -a $LOG
timeout 300 $B -b --factory-startup -t 1 --python-exit-code 1 -P unit1-build/check_dictionary.py >> $LOG 2>&1
grep "DICT LINK" $LOG
sha256sum unit1-final/Atelier-Ravi-FIX1.blend | tee -a $LOG   # must equal the first line
echo "U1 DICT SESSION DONE" | tee -a $LOG
