#!/bin/bash
R=~/workspace/projects/section-zero-blender; B=~/workspace/tools/blender-4.3.2/blender; P=$R/unit6-ravi-v2/v5-prep; A=$P/atomic
mkdir -p /tmp/u6land2 $P/audit-v5g $P/proof-v5g
echo "QUEUE $(date +%T)"
flock -w 1800 $R/render-slot/blender.lock bash -c "
echo SLOT \$(date +%T)
timeout 600 $B --factory-startup -b -Y -t 2 $P/Direction-06-Ravi-v5f-baked.blend --python-exit-code 1 -P $A/b15b_u6_copy_landing_b.py -- /tmp/u6land2/dry.blend --dry > $A/logs/U6land2-b15b-dry.log 2>&1; rc=\$?; echo DRY rc=\$rc \$(date +%T); grep -E 'B15b PASS|Error|assert' $A/logs/U6land2-b15b-dry.log | cut -c1-2000
[ \$rc -eq 0 ] || exit \$rc
timeout 600 $B --factory-startup -b -Y -t 2 $P/Direction-06-Ravi-v5f-baked.blend --python-exit-code 1 -P $A/b15b_u6_copy_landing_b.py -- $P/Direction-06-Ravi-v5g-baked.blend > $A/logs/U6land2-b15b.log 2>&1; rc=\$?; echo REAL rc=\$rc \$(date +%T); grep -E 'B15b PASS' $A/logs/U6land2-b15b.log | cut -c1-500
[ \$rc -eq 0 ] || exit \$rc
cd $R/origin-grid/stability
timeout 900 $B -b $P/Direction-06-Ravi-v5g-baked.blend -t 2 --python motion_audit.py -- --frames 1-2346 --preset u6 --out $P/audit-v5g/audit.json --dump $P/audit-v5g/dump.json > $A/logs/audit-v5g.log 2>&1; echo AUDIT rc=\$? \$(date +%T); grep -E 'OVERALL|FAIL' $A/logs/audit-v5g.log | tail -5
timeout 600 $B --factory-startup -b -Y -t 2 $P/Direction-06-Ravi-v5g-baked.blend --python-exit-code 1 -P $A/proof_u6final.py -- $P/proof-v5g 1900,2100,2162,2200,2244,2256,2273 > $A/logs/proof-v5g.log 2>&1; echo PROOF rc=\$? \$(date +%T); grep -E 'PROOF' $A/logs/proof-v5g.log | tail -3"
echo "DONE rc=$? $(date +%T)"
