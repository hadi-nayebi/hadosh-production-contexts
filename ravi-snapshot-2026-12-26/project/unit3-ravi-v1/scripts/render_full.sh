#!/bin/bash
# Full Unit 3 v1 render with the current workshop set (permanent sign), ORIGINAL numbering, one Blender at a time, -t 2.
cd ~/workspace/projects/section-zero-blender/unit3-ravi-v1/work/project
export PATH=~/workspace/tools/blender-4.3.2:$PATH
SCN=$PWD/opening/Picture-03-Ravi-v1.blend
OUT=~/workspace/projects/section-zero-blender/unit3-ravi-v1/work/seg/full
mkdir -p $OUT
LOG=~/workspace/projects/section-zero-blender/unit3-ravi-v1/logs/render_full_times.csv
echo "segment,first,last,what,seconds" > $LOG
while read n a b tag; do
  [ -s $OUT/$n.mp4 ] && { echo "$n,$a,$b,$tag,kept" >> $LOG; continue; }
  t0=$(date +%s.%N)
  timeout 2400 python3 render.py 3 $OUT/$n.mp4 --start $a --end $b --scene $SCN > $OUT/$n.log 2>&1 || { echo "FAIL $n" >> $LOG; tail -5 $OUT/$n.log >> $LOG; exit 1; }
  t1=$(date +%s.%N); echo "$n,$a,$b,$tag,$(python3 -c "print(round($t1-$t0,1))")" >> $LOG
done <<'S'
f3 170 1313 held-wide
f5 1386 4145 held-high
f1 1 83 unit2-pose
f4 1314 1385 camera-rise
f2 84 169 camera-move
S
echo DONE >> $LOG
