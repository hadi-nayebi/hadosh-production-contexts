#!/bin/bash
cd ~/workspace/projects/section-zero-blender/cut17-prep/overlay-test; export PATH=~/workspace/tools/blender-4.3.2:$PATH; L=$HOME/workspace/projects/section-zero-blender/unit3-ravi-v2/scripts/render_lock.sh
for r in "pos posA 1318 1321" "pos posB 1356 1359" "pos posC 120 121" "neg posA 1318 1321" "neg posB 1356 1359"; do set -- $r
 [ -s $1/$2.mp4 ] && continue
 P=package; [ $1 = neg ] && P=neg-package
 echo "$3 $4" > $1/$2.ranges
 (cd $P && timeout 600 $L OVERLAYTEST python3 render.py 3 ../$1/$2.mp4 --start $3 --end $4 > ../$1/$2.log 2>&1) || echo FAIL $1 $2
 echo $1 $2 $(tail -1 $1/$2.log)
done; echo ALLDONE
