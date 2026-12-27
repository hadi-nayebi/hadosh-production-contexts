#!/bin/bash
cd ~/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
echo "stage lock_wait_start $(date -Is) epoch=$(date +%s)"
exec 9>render-slot/blender.lock
flock -w 1800 9 || { echo "LOCK TIMEOUT $(date -Is)"; exit 9; }
echo "stage lock_acquired $(date -Is) epoch=$(date +%s)"
timeout 1500 $B -b --factory-startup -t 2 --python-exit-code 1 -P work/u6-gen-c1/build_asis_u6.py -- unit6-build/spec unit6-build/gen/u6-gen-c1.blend --range 1-702
rc=$?; echo "stage build_rc=$rc $(date -Is) epoch=$(date +%s)"
if [ -f unit6-build/gen/u6-gen-c1.blend ]; then
timeout 1500 $B -b unit6-build/gen/u6-gen-c1.blend --factory-startup -t 2 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- unit6-build/dump-gen gen 1-702 --look spec:unit6-build/spec/look.json
echo "stage dump_rc=$? $(date -Is) epoch=$(date +%s)"
fi
echo "stage lock_released $(date -Is) epoch=$(date +%s)"
