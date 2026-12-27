#!/bin/bash
# U6-DUMP: extract the 500 build items + camera from the watched v5g reference, then build-method dump
# + evaluated every-frame dump of the extract (read-only on both files; never saves either).
# Adapted from unit5-build/run_u5_dump.sh. Run under render-slot/blender.lock by the caller:
#   flock -w 1800 render-slot/blender.lock bash unit6-build/run_u6_dump.sh
set -u
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
SRC=unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend
REF=unit6-build/ref/u6-v5g-build-ref.blend
D=unit6-build/dump; mkdir -p $D unit6-build/proof unit6-build/ref
LOG=unit6-build/proof/u6-dump-session.log; : > $LOG
say() { echo "== $(date +%T) $*" | tee -a $LOG; }
die() { say "STOP: $*"; exit 1; }
sha256sum $SRC | tee -a $LOG
say "1 extract build items + camera"
timeout 600 $B -b --factory-startup -t 2 --python-exit-code 1 -P unit6-build/u6_extract_ref.py >> $LOG 2>&1
RC=$?; echo "rc=$RC" | tee -a $LOG; [ $RC -eq 0 ] && [ -s $REF ] || die "extract failed rc=$RC"
sha256sum $REF $SRC | tee -a $LOG
say "2 build-method dump"
timeout 600 $B -b $REF --factory-startup -t 2 --python-exit-code 1 -P unit1-inventory/inv_method/dump_build.py -- $D/dump-v5g.json >> $LOG 2>&1
RC=$?; echo "rc=$RC" | tee -a $LOG; [ $RC -eq 0 ] && [ -s $D/dump-v5g.json ] || die "build-method dump failed rc=$RC"
say "3 evaluated dump 1-2346"
timeout 1800 $B -b $REF --factory-startup -t 2 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- $D v5g 1-2346 --look auto >> $LOG 2>&1
RC=$?; echo "rc=$RC" | tee -a $LOG; [ $RC -eq 0 ] && grep -q "EVALDUMP OK v5g" $LOG || die "evaluated dump failed rc=$RC"
sha256sum $REF $SRC | tee -a $LOG
say DONE
