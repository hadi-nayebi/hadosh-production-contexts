#!/bin/bash
# render_segs.sh "a b" ... : renders each range from the v1 blend to work/seg/v1_<a>_<b>.mp4 via bl.sh (-t 1, 2 slots)
cd ~/workspace/projects/section-zero-blender/unit6-ravi-v1
B=work/project/unit-06/Direction-06-Ravi-v1.blend
for r in "$@"; do set -- $r; a=$1; b=$2; o=work/seg/v1_${a}_${b}.mp4
  t0=$(date +%s); SLOTS="$a $b" CLIP=$PWD/$o scripts/bl.sh $B work/project/unit-06/export.py > logs/render_${a}_${b}.log 2>&1; rc=$?
  echo "$(date -u +%H:%M:%S) render $a-$b rc=$rc $(( $(date +%s)-t0 )) s" | tee -a logs/renders.log
done
