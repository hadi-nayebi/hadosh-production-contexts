#!/bin/bash
# U5-grid step 4: motion audit + final camera dump in ONE slot hold (bounded wait), then pure-python checks.
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender; cd $R
L=$R/unit5-ravi-v2/project/u5-grid; FIN=$R/unit5-ravi-v2/project/Direction-05-Ravi-v7-final.blend
B=$HOME/workspace/tools/blender-4.3.2/blender; S=$R/origin-grid/stability
echo "AUDIT queued $(date -u +%T)"
flock -E 75 -w 3600 render-slot/blender.lock bash -c "
 echo AUDIT_SLOT \$(date -u +%T)
 timeout 1800 $B -b $FIN -t 2 --python $S/motion_audit.py -- --frames 1-3236 --preset u5 --out $L/audit-u5-final.json --dump $L/audit-u5-final-dump.json > $L/audit.out 2>&1
 echo AUDIT_RC \$? \$(date -u +%T)
 timeout 600 $B -b $FIN -t 2 --python-exit-code 1 --python $S/dump_cam_fcurve.py -- $L/u5-camera-final.json > $L/camdump.out 2>&1
 echo CAMDUMP_RC \$? \$(date -u +%T)
"
echo FLOCK_RC $?
cd $S && python3 check_camera.py > $L/check_camera-path.txt 2>&1; echo CHECKCAM_PATH_RC $?
python3 check_final_camera.py $L/u5-camera-final.json > $L/check_camera-final.txt 2>&1; echo CHECKCAM_FINAL_RC $?
