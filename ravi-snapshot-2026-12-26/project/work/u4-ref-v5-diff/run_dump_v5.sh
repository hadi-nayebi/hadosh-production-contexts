#!/bin/bash
# U4-REF-V5-DIFF: read-only evaluated dump of the WATCHED Unit 4 picture (v5-C5), same tool/options as accepted v3 dump.
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
REF=unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v5-C5.blend
SHA=2e3ab724f083195f5761dafd87595cb806a5e0eecac92b6b965723e24d9026f2
D=unit4-build/dump-v5; LOG=work/u4-ref-v5-diff/dump-v5.log; : > $LOG
[ "$(sha256sum $REF|cut -d' ' -f1)" = "$SHA" ] || { echo "SHA BEFORE MISMATCH" | tee -a $LOG; exit 1; }
echo "sha before OK $(date +%T)" | tee -a $LOG
export GRID_EDGE_FADE=1   # as ru4_render.sh (only read by fast/raster.cpp; no effect on scene state)
timeout 1200 $B -b $REF --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $D v5 --look auto >> $LOG 2>&1
RC=$?
echo "blender rc=$RC $(date +%T)" | tee -a $LOG
[ "$(sha256sum $REF|cut -d' ' -f1)" = "$SHA" ] && echo "sha after OK" | tee -a $LOG || echo "SHA AFTER MISMATCH" | tee -a $LOG
grep -q "EVALDUMP OK v5" $LOG && echo DUMP_OK | tee -a $LOG
exit $RC
