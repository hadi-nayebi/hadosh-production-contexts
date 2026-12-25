#!/bin/bash
# U1-LLM-TEXT: ONE Ravi-admitted Blender session (two short 1-thread processes, no render).
# Run from project root:  flock -w 60 render-slot/blender.lock bash unit1-build/run_u1_llm_session.sh
set -u
cd ~/workspace/projects/section-zero-blender
B=~/workspace/tools/blender-4.3.2/blender
P=unit1-build/proof
LOG=$P/llm-session.log
: > $LOG
cp -n kit/workshop_set.blend kit/assets/backup/workshop_set.pre-llm-20261225.blend
sha256sum kit/workshop_set.blend kit/assets/backup/workshop_set.pre-llm-20261225.blend | tee -a $LOG
timeout 300 $B -b kit/workshop_set.blend --factory-startup -t 1 --python-exit-code 1 -P unit1-build/set_remove_llm.py >> $LOG 2>&1 \
  || { echo "REMOVE FAILED - restoring backup" | tee -a $LOG; cp kit/assets/backup/workshop_set.pre-llm-20261225.blend kit/workshop_set.blend; exit 1; }
timeout 300 $B -b kit/workshop_set.blend --factory-startup -t 1 --python-exit-code 1 \
  -P unit1-fix2/set_dump.py -- $P/dump-set-after-llm.json 1 >> $LOG 2>&1
if python3 unit1-build/set_remove_llm_compare.py $P/dump-set-after.json $P/dump-set-after-llm.json | tee -a $LOG | grep -q "COMPARE PASS"; then
  python3 unit1-build/set_llm_spec.py | tee -a $LOG
  echo "U1 LLM SESSION DONE" | tee -a $LOG
else
  echo "COMPARE FAILED - restoring backup" | tee -a $LOG
  cp kit/assets/backup/workshop_set.pre-llm-20261225.blend kit/workshop_set.blend; exit 1
fi
