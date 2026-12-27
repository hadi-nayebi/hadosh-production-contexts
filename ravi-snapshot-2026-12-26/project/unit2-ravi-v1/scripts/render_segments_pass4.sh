#!/bin/bash
# Pass 4 (the one merged pass for Hadi's 00:46 decisions): per-asset exits (shrink) + canoe bounce tail.
# Frames already rendered from an identical scene state (pass 3: sign, arcs, bounces; pass 1: untouched stretches) are reused.
# One render at a time, blender -t 2 (render.py), and each render waits until >= 1500 MB memory is available.
cd ~/workspace/projects/section-zero-blender/unit2-ravi-v1/work/project
export PATH=~/workspace/tools/blender-4.3.2:$PATH
SCN=$PWD/opening/Picture-02-Ravi-v1.blend
OUT=~/workspace/projects/section-zero-blender/unit2-ravi-v1/work/seg/pass4
LOG=~/workspace/projects/section-zero-blender/unit2-ravi-v1/logs/render_times_pass4.csv
echo "segment,first,last,change,seconds,mem_avail_mb_at_start,waited_s" > $LOG
while read n a b tag; do
  w0=$(date +%s); for _i in 1 2 3 4 5 6; do av=$(free -m | awk '/Mem:/{print $7}'); pr=$(awk -F"[= ]" '/some/{print int($3)}' /proc/pressure/memory); [ "$av" -ge 450 ] && [ "$pr" -lt 10 ] && break; sleep 10; done; w1=$(date +%s)
  m=$(free -m | awk '/Mem:/{print $7}')
  t0=$(date +%s.%N)
  python3 render.py 2 $OUT/$n.mp4 --start $a --end $b --scene $SCN > $OUT/$n.log 2>&1 || { echo "FAIL $n" >> $LOG; tail -5 $OUT/$n.log >> $LOG; exit 1; }
  t1=$(date +%s.%N); echo "$n,$a,$b,$tag,$(python3 -c "print(round($t1-$t0,1))"),$m,$((w1-w0))" >> $LOG
done <<'S'
r1 417 457 X1
r2 836 845 C9-canoe-bounce-tail
r3 1080 1110 X2
r4 1271 1307 X3
r5 1407 1446 X4
r6 1677 1698 X5
r7 2246 2264 X6
r8 2438 2459 X7
S
echo DONE >> $LOG
