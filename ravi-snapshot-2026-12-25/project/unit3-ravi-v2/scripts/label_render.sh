#!/bin/bash
cd ~/workspace/projects/section-zero-blender/unit3-ravi-v2/work/project
export PATH=~/workspace/tools/blender-4.3.2:$PATH
O=~/workspace/projects/section-zero-blender/unit3-ravi-v2/label-test/raw; mkdir -p $O
for f in 300 1100 2700 3730; do for v in v1:Picture-03-Ravi-v1 l24:Picture-03-label24; do
 t=${v%%:*}; s=${v#*:}; [ -s $O/$t-$f.mp4 ] && continue
 t0=$(date +%s); timeout 600 python3 render.py 3 $O/$t-$f.mp4 --start $f --end $f --scene $PWD/opening/$s.blend > $O/$t-$f.log 2>&1 || echo FAIL $t $f
 echo $t $f $(( $(date +%s)-t0 ))s
done; done; echo DONE
