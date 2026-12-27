#!/bin/bash
# Proof renders of the re-timed Unit 3 scene (new numbering), one thread, through the shared Unit 3 render lock.
R=~/workspace/projects/section-zero-blender/cut17-prep/retime; cd $R/proj; export PATH=~/workspace/tools/blender-4.3.2:$PATH
SC=${1:-$R/proj/opening/Picture-03-test-RETIMED.blend}; O=${2:-$R/proof3}
for r in "p420 419 422" "p855 845 848" "p1098 1076 1090" "p1648 1637 1640" "p3235 3214 3217" "p3480 3451 3454" "p4070 4025 4028" "cam1 1302 1308" "cam2 1372 1377"; do set -- $r
 [ -s $O/$1.mp4 ] && continue
 timeout 600 ~/workspace/projects/section-zero-blender/unit3-ravi-v2/scripts/render_lock.sh RETIME python3 render.py 3 $O/$1.mp4 --start $2 --end $3 --scene $SC > $O/$1.log 2>&1 || echo FAIL $1
 echo $1 $2 $3 $(tail -1 $O/$1.log)
done; echo DONE
