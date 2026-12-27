#!/bin/bash
# Coordinator render, Blender -t 1 only. Ranges (rendered numbering):
# C1 shrink 3-17, flash 692-735, HISTORY 1402-1423. Backdrops cam3..17,97.
set -e
cd ~/workspace/projects/section-zero-blender/unit4-ravi-v1
export PATH=~/workspace/tools/blender-4.3.2:$PATH
CACHE=$PWD/items/R-merge/cache
mkdir -p $CACHE/u4 items/R-merge/seg
if [ ! -s $CACHE/u4/cam0097.png ]; then
  t0=$(date +%s)
  CACHE=$CACHE UNIT=4 VIEWS=3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,97 \
    timeout 900 blender --factory-startup -b -Y -t 1 work/project/unit-01/Atelier.blend \
    --python-exit-code 1 -P work/project/backdrop.py > items/R-merge/backdrops.log 2>&1
  echo backdrops $(( $(date +%s)-t0 ))s
fi
for r in "c1 3 17" "flash 692 735" "hist 1402 1423"; do
  set -- $r
  [ -s items/R-merge/seg/$1.mp4 ] && { echo skip $1; continue; }
  t0=$(date +%s)
  LO=$2 HI=$3 CACHE=$CACHE OUT=$1.mp4 timeout 600 blender --factory-startup -b -Y -t 1 \
    items/R-merge/Picture-04-Ravi-v1.blend --python-exit-code 1 \
    -P work/project/opening/film.py > items/R-merge/seg/$1.log 2>&1
  mv $CACHE/u4/$1.mp4 items/R-merge/seg/$1.mp4
  echo $1 $2 $3 $(( $(date +%s)-t0 ))s
done
echo RENDER_DONE
