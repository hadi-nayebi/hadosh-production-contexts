#!/bin/bash
R=~/workspace/projects/section-zero-blender; B=~/workspace/tools/blender-4.3.2/blender; P=$R/unit6-ravi-v2/v5-prep; A=$P/atomic
S=$P/Direction-06-Ravi-v5f-baked.blend
echo "QUEUE $(date +%T)"
flock -w 1800 $R/render-slot/blender.lock bash -c "
echo SLOT \$(date +%T)
cd $R/origin-grid/stability
timeout 900 $B -b $S -t 2 --python motion_audit.py -- --frames 1-2346 --preset u6 --out $P/audit-v5f/audit.json --dump $P/audit-v5f/dump.json > $A/logs/audit-v5f.log 2>&1; echo AUDIT rc=\$? \$(date +%T)
timeout 600 $B --factory-startup -b -Y -t 2 $S --python-exit-code 1 -P $A/proof_u6final.py -- $P/proof-v5f 1700,1900,2100,2200,2220,2244,2256,2268,2273,2346 > $A/logs/proof-v5f.log 2>&1; echo PROOF rc=\$? \$(date +%T)"
grep -E "OVERALL|FAIL" $A/logs/audit-v5f.log | tail -5
