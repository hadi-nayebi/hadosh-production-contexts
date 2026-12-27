#!/bin/bash
# U5-C1-DRAFT dump of the reference extract (read-only; never saves). See u5_extract_ref.py for why an extract.
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
REF=unit5-build/ref/u5-v7-build-ref.blend
RANGE=${1:-1-3236}
D=unit5-build/dump; LOG=unit5-build/proof/u5-dump-session.log; : > $LOG
say() { echo "== $(date +%T) $*" | tee -a $LOG; }
sha256sum $REF unit5-ravi-v2/project/Direction-05-Ravi-v7-land.blend | tee -a $LOG
say "1 build-method dump"
timeout 600 $B -b $REF --factory-startup -t 2 --python-exit-code 1 -P unit1-inventory/inv_method/dump_build.py -- $D/dump-v7.json >> $LOG 2>&1; echo "rc=$?" | tee -a $LOG
say "2 evaluated dump $RANGE"
timeout 1800 $B -b $REF --factory-startup -t 2 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $D v7 $RANGE --look auto >> $LOG 2>&1; echo "rc=$?" | tee -a $LOG
sha256sum $REF | tee -a $LOG; say DONE
