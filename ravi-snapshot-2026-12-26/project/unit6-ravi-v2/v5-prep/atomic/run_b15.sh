#!/bin/bash
R=~/workspace/projects/section-zero-blender; B=~/workspace/tools/blender-4.3.2/blender; P=$R/unit6-ravi-v2/v5-prep; A=$P/atomic
echo "QUEUE $(date +%T)"
flock -w 1800 $R/render-slot/blender.lock bash -c "
echo SLOT \$(date +%T)
timeout 600 $B --factory-startup -b -Y -t 2 $P/Direction-06-Ravi-v5e-baked.blend --python-exit-code 1 -P $A/b15_u6_copy_landing.py -- /tmp/u6land/dry.blend --dry > $A/logs/U6land-b15-dry.log 2>&1; rc=\$?; echo DRY rc=\$rc \$(date +%T); grep -E 'B15 PASS|Error|assert' $A/logs/U6land-b15-dry.log | cut -c1-1500; tail -5 $A/logs/U6land-b15-dry.log
[ \$rc -eq 0 ] || exit \$rc
timeout 600 $B --factory-startup -b -Y -t 2 $P/Direction-06-Ravi-v5e-baked.blend --python-exit-code 1 -P $A/b15_u6_copy_landing.py -- $P/Direction-06-Ravi-v5f-baked.blend > $A/logs/U6land-b15.log 2>&1; rc=\$?; echo REAL rc=\$rc \$(date +%T); grep -E 'B15 PASS' $A/logs/U6land-b15.log | cut -c1-300; exit \$rc"
