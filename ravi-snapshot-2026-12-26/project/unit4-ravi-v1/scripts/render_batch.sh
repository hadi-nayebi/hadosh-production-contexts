#!/bin/bash
# ONE shared batch render, union of changed frames (rendered numbering, post C8 pull). One Blender, -t 2.
cd ~/workspace/projects/section-zero-blender/unit4-ravi-v1/work/project
export PATH=~/workspace/tools/blender-4.3.2:$PATH
O=~/workspace/projects/section-zero-blender/unit4-ravi-v1/work/seg
for r in "s01 1 47" "s02 75 92" "s03 230 250" "s04 358 378" "s05 490 518" "s06 560 630" "s07 684 800" "s08 1060 1075" "s09 1271 1450" "s10 1451 1650" "s11 1651 1800" "s12 1801 1900"; do set -- $r
 [ -s $O/$1.mp4 ] && { echo skip $1; continue; }
 t0=$(date +%s)
 timeout 1200 python3 render.py 4 $O/$1.mp4 --start $2 --end $3 --scene $PWD/opening/Picture-04-Ravi-v1.blend > $O/$1.log 2>&1 || echo FAIL $1
 echo $1 $2 $3 $(( $(date +%s)-t0 ))s
done; echo DONE
