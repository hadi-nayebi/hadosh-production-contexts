#!/bin/bash
# ONE admitted Blender session for: U1-DICT-CONTROL (in-motion FIX1 dump), U1-SET-CLEAN + SET-TRUTH-U1 apply,
# LIB-DESKWORDS build + link proof, kit asset_place/rig_control selftest.
# Ravi runs it under the slot lock:  flock -w 60 render-slot/blender.lock unit1-build/run_u1_assets_session.sh
# Sequential Blender processes, 1 thread each, bounded timeouts, no renders except check_set's two set frames.
set -e
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
P=unit1-build/proof; mkdir -p $P kit/assets/backup
LOG=$P/assets-session.log; : > $LOG
step(){ echo "== $(date +%T) $1" | tee -a $LOG; }

step "0 backup set"
[ -f kit/assets/backup/workshop_set.pre-clean-20261225.blend ] || cp -p kit/workshop_set.blend kit/assets/backup/workshop_set.pre-clean-20261225.blend
sha256sum kit/workshop_set.blend kit/assets/backup/workshop_set.pre-clean-20261225.blend | tee -a $LOG

step "1 FIX1 dictionary in-motion dump (read-only)"
timeout 300 $B -b unit1-final/Atelier-Ravi-FIX1.blend --factory-startup -t 1 --python-exit-code 1 \
  -P unit1-fix2/set_dump.py -- $P/dump-fix1-dict.json 211,216,220,225,230,236,241,245,249,1136,1142,1150,1155,1160,1168 >> $LOG 2>&1
python3 unit1-build/proof_dict_control.py --motion $P/dump-fix1-dict.json | tail -3 | tee -a $LOG

step "2 set clean + sign truth"
timeout 300 $B -b kit/workshop_set.blend --factory-startup -t 1 --python-exit-code 1 -P unit1-build/set_clean.py >> $LOG 2>&1
grep "SET CLEAN OK" $LOG
timeout 300 $B -b kit/workshop_set.blend --factory-startup -t 1 --python-exit-code 1 \
  -P unit1-fix2/set_dump.py -- $P/dump-set-after.json 1 >> $LOG 2>&1
python3 unit1-build/set_clean_compare.py unit1-fix2/proof/dump-set.json $P/dump-set-after.json | tee -a $LOG

step "3 kit/check_set.py"
timeout 400 $B -b --factory-startup -t 1 --python-exit-code 1 -P kit/check_set.py >> $LOG 2>&1 || echo "CHECK SET exit nonzero" | tee -a $LOG
grep -E "^(PASS|FAIL)|CHECK SET|mean brightness" $LOG | tail -12

step "4 desk words library"
timeout 300 $B -b unit1-final/Atelier-Ravi-FIX1.blend --factory-startup -t 1 --python-exit-code 1 -P unit1-build/build_desk_words.py >> $LOG 2>&1
grep -E "DESK WORDS LIB OK|FONTS" $LOG

step "5 desk words link proof"
timeout 300 $B -b --factory-startup -t 1 --python-exit-code 1 -P unit1-build/check_desk_words.py >> $LOG 2>&1 || true
grep "DESK WORDS LINK" $LOG

step "6 asset_place + rig_control selftest"
timeout 300 $B -b --factory-startup -t 1 --python-exit-code 1 -P kit/selftest_asset_place.py >> $LOG 2>&1 || true
grep -E "^(PASS|FAIL) [1-5]|ASSET PLACE SELFTEST" $LOG
step "done"
echo "U1 ASSETS SESSION DONE"
