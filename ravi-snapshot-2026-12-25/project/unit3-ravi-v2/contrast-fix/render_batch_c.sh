#!/bin/bash
# ONE batch render of only the three accent ranges, on the merged contrast scene, ONE thread (Unit 4 render may be running).
cd ~/workspace/projects/section-zero-blender/unit3-ravi-v2/work/project
export PATH=~/workspace/tools/blender-4.3.2:$PATH
O=~/workspace/projects/section-zero-blender/unit3-ravi-v2/contrast-fix/seg
for r in "c1 1508 1536" "c2 2905 2950" "c3 3958 3994"; do set -- $r
 [ -s $O/$1.mp4 ] && continue; t0=$(date +%s)
 timeout 900 python3 render_t1.py 3 $O/$1.mp4 --start $2 --end $3 --scene $PWD/opening/Picture-03-Ravi-v2c.blend > $O/$1.log 2>&1 || echo FAIL $1
 echo $1 $2 $3 $(( $(date +%s)-t0 ))s
done; echo DONE
