#!/bin/bash
# Render only the changed ranges of Unit 3 v1 (ORIGINAL frame numbers), one Blender at a time, -t 2.
cd ~/workspace/projects/section-zero-blender/unit3-ravi-v1/work/project
export PATH=~/workspace/tools/blender-4.3.2:$PATH
SCN=$PWD/opening/Picture-03-Ravi-v1.blend
OUT=~/workspace/projects/section-zero-blender/unit3-ravi-v1/work/seg
LOG=~/workspace/projects/section-zero-blender/unit3-ravi-v1/logs/render_times.csv
echo "segment,first,last,change,seconds" > $LOG
while read n a b tag; do
  rm -f $OUT/$n.mp4
  t0=$(date +%s.%N)
  timeout 900 python3 render.py 3 $OUT/$n.mp4 --start $a --end $b --scene $SCN > $OUT/$n.log 2>&1 || { echo "FAIL $n" >> $LOG; tail -5 $OUT/$n.log >> $LOG; exit 1; }
  t1=$(date +%s.%N); echo "$n,$a,$b,$tag,$(python3 -c "print(round($t1-$t0,1))")" >> $LOG
done <<'S'
r01 70 100 C2-X1,X2
r02 175 240 C2-X3,X4+C1-galleon
r03 580 610 C2-X5
r04 675 714 C1-yacht
r05 893 932 C1-runabout
r06 1228 1292 C3
r07 1699 1758 C1-canoe,kayak
r08 2415 2620 C4+C2-X6+C1-vessel-words
r09 3669 3692 C2-X7
S
echo DONE >> $LOG
