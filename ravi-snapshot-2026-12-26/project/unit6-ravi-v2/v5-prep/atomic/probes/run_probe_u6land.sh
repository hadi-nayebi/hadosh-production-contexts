#!/bin/bash
R=~/workspace/projects/section-zero-blender; B=~/workspace/tools/blender-4.3.2/blender; P=$R/unit6-ravi-v2/v5-prep
D=$P/atomic/probes
echo "QUEUE $(date +%T)"
flock -w 1800 $R/render-slot/blender.lock bash -c "
echo SLOT \$(date +%T)
timeout 600 $B --factory-startup -b -Y -t 2 $P/Direction-06-Ravi-v5e-baked.blend --python-exit-code 1 -P $D/probe_u6land.py -- $D/u6land-v5e.json 2>&1 | grep -E 'PROBE|Error|Traceback|assert' 
timeout 600 $B --factory-startup -b -Y -t 2 $R/unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v4b.blend --python-exit-code 1 -P $D/probe_u6land.py -- $D/u6land-v4b.json 2>&1 | grep -E 'PROBE|Error|Traceback|assert'
echo DONE \$(date +%T)"
