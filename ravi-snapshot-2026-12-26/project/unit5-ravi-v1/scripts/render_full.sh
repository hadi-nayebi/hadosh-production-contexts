#!/bin/bash
# Full Unit 5 v1 re-render, one Blender at a time, -t 1 (a Unit 4 -t 2 render may be running). Uses the unit's own export.py path.
cd ~/workspace/projects/section-zero-blender/unit5-ravi-v1/work/project
B=~/workspace/tools/blender-4.3.2/blender
for s in "1 800" "801 1600" "1601 2400" "2401 3075"; do set -- $s; o=../seg/full_$1.mp4; [ -f $o ] && continue
  t=$(date +%s); CLIP=$o SLOTS="$1 $2" OPENBLAS_NUM_THREADS=1 timeout 900 $B --factory-startup -b -t 1 -Y Direction-05-Ravi-v1.blend --python-exit-code 1 -P export.py > ../seg/full_$1.log 2>&1
  echo "full $1-$2 rc=$? $(( $(date +%s)-t )) s"; done
