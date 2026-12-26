#!/bin/bash
# Pass 3 (merged): Cut 14 sign stage.py + shared 80-px arc rule + Unit 1 landing bounces. One render at a time, blender -t 2.
cd ~/workspace/projects/section-zero-blender/unit2-ravi-v1/work/project
export PATH=~/workspace/tools/blender-4.3.2:$PATH
SCN=$PWD/opening/Picture-02-Ravi-v1.blend
OUT=~/workspace/projects/section-zero-blender/unit2-ravi-v1/work/seg/pass3
LOG=~/workspace/projects/section-zero-blender/unit2-ravi-v1/logs/render_times_pass3.csv
echo "segment,first,last,change,seconds,mem_avail_mb_at_start" > $LOG
while read n a b tag; do
  m=$(free -m | awk '/Mem:/{print $7}')
  t0=$(date +%s.%N)
  python3 render.py 2 $OUT/$n.mp4 --start $a --end $b --scene $SCN > $OUT/$n.log 2>&1 || { echo "FAIL $n" >> $LOG; tail -5 $OUT/$n.log >> $LOG; exit 1; }
  t1=$(date +%s.%N); echo "$n,$a,$b,$tag,$(python3 -c "print(round($t1-$t0,1))"),$m" >> $LOG
done <<'S'
n01 1 175 sign+A-ID+L-ID
n02 176 360 B-4-in+B-4-hop
n05 700 835 A-TR+L-TR+pause775
n07 1500 1750 A-RK+L-RK
n09 1751 1800 A-ERA+L-ERA
S
echo DONE >> $LOG
