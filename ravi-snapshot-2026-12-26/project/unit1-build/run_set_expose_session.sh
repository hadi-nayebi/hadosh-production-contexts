#!/bin/bash
# U1-SET-EXPOSE (+ dictionary out of the set, + desk-words font repath): ONE admitted Blender session.
# Ravi runs it under the slot lock (never a worker):
#   cd ~/workspace/projects/section-zero-blender
#   timeout 1200 flock -w 60 render-slot/blender.lock bash unit1-build/run_set_expose_session.sh
# Sequential Blender processes, 1 thread each, bounded timeouts. Renders: 3 frames in check_set_expose_render.py
# + kit/check_set.py's 2 frames (that also closes U1-SET-LOOKMASK's in-Blender check).
# sets.json is switched to 'Workshop environment' ONLY if the set edit, the pure compare and the render proof pass.
set -e
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
P=unit1-build/proof; BK=kit/assets/backup/workshop_set.pre-expose-20261225.blend
BKD=kit/assets/backup/desk_words.pre-fonts-20261225.blend
LOG=$P/set-expose-session.log; : > $LOG
step(){ echo "== $(date +%T) $1" | tee -a $LOG; }
backup(){ [ -f "$2" ] && { echo "backup $2 exists already: file may be edited; refusing" | tee -a $LOG; exit 2; }
  cp -p "$1" "$2"; a=$(sha256sum < "$1"); b=$(sha256sum < "$2"); echo "$1 $a / backup $b" | tee -a $LOG
  [ "$a" = "$b" ] || { echo "BACKUP SHA MISMATCH $1" | tee -a $LOG; exit 3; }; }

step "0 backups (SHA-256 must match)"
backup kit/workshop_set.blend $BK
backup kit/assets/desk_words.blend $BKD

step "1 dump current set (before)"
timeout 300 $B -b kit/workshop_set.blend --factory-startup -t 1 --python-exit-code 1 \
  -P unit1-fix2/set_dump.py -- $P/dump-set-before-expose.json 1 >> $LOG 2>&1

step "2 set_expose.py (mover collections, environment, dictionary out, CRT inputs exposed; save)"
timeout 300 $B -b kit/workshop_set.blend --factory-startup -t 1 --python-exit-code 1 -P unit1-build/set_expose.py >> $LOG 2>&1
grep "SET EXPOSE OK" $LOG

step "3 dump after + pure-Python compare"
timeout 300 $B -b kit/workshop_set.blend --factory-startup -t 1 --python-exit-code 1 \
  -P unit1-fix2/set_dump.py -- $P/dump-set-after-expose.json 1 >> $LOG 2>&1
CMP=0; python3 unit1-build/set_expose_compare.py $P/dump-set-before-expose.json $P/dump-set-after-expose.json \
  $P/set-expose-apply.json > $P/set-expose-compare.out 2>&1 || CMP=1
tail -15 $P/set-expose-compare.out | tee -a $LOG

step "4 before/after render + instances + positive control"
RND=0; timeout 400 $B -b --factory-startup -t 1 --python-exit-code 1 -P unit1-build/check_set_expose_render.py -- \
  $BK kit/workshop_set.blend >> $LOG 2>&1 || RND=1
grep -E "^(PASS|FAIL)|SET EXPOSE RENDER" $LOG | tail -12

step "5 kit/check_set.py (Unit 3 look match, sign mask)"
timeout 400 $B -b --factory-startup -t 1 --python-exit-code 1 -P kit/check_set.py >> $LOG 2>&1 || echo "CHECK SET exit nonzero" | tee -a $LOG
grep -E "^(PASS|FAIL)|CHECK SET|INFO unmasked" $LOG | tail -10

step "6 sets.json -> 'Workshop environment' (only if compare and render passed)"
if [ $CMP = 0 ] && [ $RND = 0 ]; then python3 unit1-build/patch_sets_after_expose.py | tee -a $LOG
else echo "NOT PATCHED: compare=$CMP render=$RND (sets.json still says 'Workshop set'; restore set from $BK if needed)" | tee -a $LOG; fi

step "7 desk-words fonts -> kit/fonts (asserts before save) + link proof"
timeout 300 $B -b kit/assets/desk_words.blend --factory-startup -t 1 --python-exit-code 1 -P unit1-build/fonts_repath.py >> $LOG 2>&1 \
  || echo "FONTS REPATH FAILED (desk_words.blend not saved)" | tee -a $LOG
grep -E "FONTS REPATH" $LOG
timeout 300 $B -b --factory-startup -t 1 --python-exit-code 1 -P unit1-build/check_desk_words.py >> $LOG 2>&1 || true
grep "DESK WORDS LINK" $LOG | tail -1
step "done"
