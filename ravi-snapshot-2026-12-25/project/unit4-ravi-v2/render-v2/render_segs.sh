#!/bin/bash
# Unit 4 v2 full render, v1 route (render.py 4), segmented for slot sharing/resume.
cd ~/workspace/projects/section-zero-blender/unit4-ravi-v2/work/project || exit 1
export PATH=~/workspace/tools/blender-4.3.2:$PATH
O=~/workspace/projects/section-zero-blender/unit4-ravi-v2/render-v2/seg
SCENE=$PWD/opening/Picture-04-Ravi-v2.blend
for r in "s1 1 400" "s2 401 900" "s3 901 1400" "s4 1401 1841" "s5 1842 1962"; do set -- $r
  if [ -s $O/$1.mp4 ]; then echo "skip $1 $(date +%H:%M:%S)"; continue; fi
  echo "START $1 $2 $3 $(date +%H:%M:%S)"
  t0=$(date +%s); ok=0
  for try in $(seq 1 40); do
    if flock -w 60 /home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock timeout 3600 python3 render.py 4 $O/$1.mp4 --start $2 --end $3 --scene $SCENE > $O/$1.log 2>&1; then ok=1; break; fi
    rc=$?
    if [ -s $O/$1.mp4 ]; then ok=1; break; fi
    # flock timeout rc=1 with no log progress vs render failure: check log tail
    if grep -qE "Traceback|Error|ValueError" $O/$1.log 2>/dev/null; then echo "RENDERFAIL $1 try$try"; tail -20 $O/$1.log; break; fi
    echo "slot busy $1 try$try $(date +%H:%M:%S)"; sleep 20
  done
  echo "END $1 ok=$ok $(( $(date +%s)-t0 ))s $(date +%H:%M:%S)"
  [ $ok = 1 ] || exit 1
done
echo ALLDONE $(date +%H:%M:%S)
