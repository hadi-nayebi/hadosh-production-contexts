#!/bin/bash
# U34-SESSIONS: run INSIDE one flock hold. U3 redo -> v9, U4 redo -> v8, then both gates (evaluated depsgraph, every frame).
cd ~/workspace/projects/section-zero-blender
B=~/workspace/tools/blender-4.3.2/blender
D=fix-u34-apply2/redo
U3=unit3-ravi-v3/work/project/opening; U4=unit4-ravi-v2/work/project/opening
echo "start $(date +%T)"
timeout 1200 $B -b --factory-startup -t 2 --python-exit-code 1 -P $D/u3_redo.py -- $PWD/$U3/Picture-03-Ravi-v9.blend > $D/u3-redo.log 2>&1; echo "u3 exit $? $(date +%T)"
timeout 1200 $B -b --factory-startup -t 2 --python-exit-code 1 -P $D/u4_redo.py -- $PWD/$U4/Picture-04-Ravi-v8.blend > $D/u4-redo.log 2>&1; echo "u4 exit $? $(date +%T)"
if [ -f $U4/Picture-04-Ravi-v8.blend ]; then
timeout 2400 $B -b $U4/Picture-04-Ravi-v8.blend -t 2 --python origin-grid/stability/motion_audit.py -- --frame-spec u4 --eval depsgraph --frame-out $D/fd-u4v8.json --dump $D/wd-u4v8.json --out $D/gate-u4v8.json > $D/gate-u4v8.log 2>&1; echo "gate u4 exit $? $(date +%T)"
fi
if [ -f $U3/Picture-03-Ravi-v9.blend ]; then
timeout 3600 $B -b $U3/Picture-03-Ravi-v9.blend -t 2 --python origin-grid/stability/motion_audit.py -- --frame-spec u3 --eval depsgraph --frame-out $D/fd-u3v9.json --dump $D/wd-u3v9.json --out $D/gate-u3v9.json > $D/gate-u3v9.log 2>&1; echo "gate u3 exit $? $(date +%T)"
fi
echo done
