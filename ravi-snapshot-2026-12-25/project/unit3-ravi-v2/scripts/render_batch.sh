#!/bin/bash
# ONE batch render of the union of changed frames (Hadi 04:39/04:42). Sequential, one Blender, -t 2 via render.py.
cd ~/workspace/projects/section-zero-blender/unit3-ravi-v2/work/project
export PATH=~/workspace/tools/blender-4.3.2:$PATH
O=~/workspace/projects/section-zero-blender/unit3-ravi-v2/work/seg
for r in "s1 1508 1536" "s2 2905 3012" "s3 3958 3994"; do set -- $r
 [ -s $O/$1.mp4 ] && continue; t0=$(date +%s)
 timeout 900 python3 render.py 3 $O/$1.mp4 --start $2 --end $3 --scene $PWD/opening/Picture-03-Ravi-v2.blend > $O/$1.log 2>&1 || echo FAIL $1
 echo $1 $2 $3 $(( $(date +%s)-t0 ))s
done; echo DONE
