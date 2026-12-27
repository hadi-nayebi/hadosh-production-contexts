#!/bin/bash
# U6-GEN-INPUTS dump: ONE Blender session on the Unit 6 reference, read-only, never saves, no render.
# Adapted from unit4-build/run_u4_dump.sh (accepted pattern).
# Reference identification (U6-GEN-INPUTS, Dec 26 2026): Hadi watched joined Units 1-6 Dec 24 20:24 EST
# (watch-all/versions-upto.json, Unit 6 = unit6-ravi-v2/deliver/Unit-06-Ravi-v5b.mp4, 2346 f).
# v5b = v5 render + splice f2100-2346 (U6-land/U6-land2); v5g-baked is the last scene of that chain and
# carries every change seen (b15b copy landing, 23:46 UTC = 18:46 EST, before v5b mp4 23:53 UTC).
# Machine mtimes are UTC (EST = UTC-5).
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
REF=unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend
REF_SHA=$(sha256sum $REF | cut -d' ' -f1)
FRAMES=2346
D=unit6-build/dump; mkdir -p $D unit6-build/proof
LOG=unit6-build/proof/u6-dump-session.log; : > $LOG
say() { echo "== $(date +%T) $*" | tee -a $LOG; }
die() { say "STOP: $*"; exit 1; }
echo "REF_SHA $REF_SHA" | tee -a $LOG
say "1 Blender: build-method dump v5g"
timeout 180 $B -b $REF --factory-startup -t 1 --python-exit-code 1 -P unit1-inventory/inv_method/dump_build.py -- $D/dump-v5g.json >> $LOG 2>&1
[ -s $D/dump-v5g.json ] || die "build-method dump missing"
say "2 Blender: evaluated render-state dump v5g, every frame"
timeout 1500 $B -b $REF --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $D v5g --look auto >> $LOG 2>&1
RC=$?; [ $RC -eq 0 ] && grep -q "EVALDUMP OK v5g" $LOG || die "evaluated dump failed rc=$RC"
say "3 plain: accept (no waivers declared; result recorded, not gating)"
python3 unit2-build/check_dump.py $D v5g --frames $FRAMES --sha $REF_SHA --inv $D/dump-v5g.json 2>&1 | tee -a $LOG
[ "$(sha256sum $REF | cut -d' ' -f1)" = "$REF_SHA" ] && say "reference unchanged" || die "REFERENCE CHANGED"
du -sh $D | tee -a $LOG
echo "U6 DUMP SESSION DONE" | tee -a $LOG
