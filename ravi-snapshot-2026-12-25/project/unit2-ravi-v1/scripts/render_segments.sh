#!/bin/bash
# Render Unit 2 v1 in segments (new frame numbers), timing each. Segment = change it carries.
cd ~/workspace/projects/section-zero-blender/unit2-ravi-v1/work/project
export PATH=~/workspace/tools/blender-4.3.2:$PATH
SCN=$PWD/opening/Picture-02-Ravi-v1.blend
OUT=~/workspace/projects/section-zero-blender/unit2-ravi-v1/work/seg
LOG=~/workspace/projects/section-zero-blender/unit2-ravi-v1/logs/render_times.csv
echo "segment,first,last,change,seconds" > $LOG
while read n a b tag; do
  t0=$(date +%s.%N)
  python3 render.py 2 $OUT/$n.mp4 --start $a --end $b --scene $SCN > $OUT/$n.log 2>&1 || { echo "FAIL $n" >> $LOG; tail -5 $OUT/$n.log >> $LOG; exit 1; }
  t1=$(date +%s.%N); echo "$n,$a,$b,$tag,$(python3 -c "print(round($t1-$t0,1))")" >> $LOG
done <<'S'
s01 1 140 A-ID
s02 141 174 none
s03 175 360 B
s04 361 699 P
s05 700 835 A-TR
s06 836 1499 P
s07 1500 1577 A-RK
s08 1578 1750 P
s09 1751 1767 A-ERA
s10 1768 2748 P
S
echo DONE >> $LOG
