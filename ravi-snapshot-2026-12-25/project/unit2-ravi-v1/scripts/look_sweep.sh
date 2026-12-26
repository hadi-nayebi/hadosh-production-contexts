#!/bin/bash
# Look-match sweep: fast tray path shadow settings vs the Cycles reference frame (F783). One Blender at a time, -t 2.
W=~/workspace/projects/section-zero-blender/unit2-ravi-v1; P=$W/work/project; export PATH=~/workspace/tools/blender-4.3.2:$PATH
mkdir -p /tmp/u2/sweep; cd $P; OUT=$W/logs/look_sweep.txt; : > $OUT
for cfg in "1 2.8 6 1" "0.6 2.8 6 1" "0.6 4 8 2" "0.5 5 10 2" "0.6 5 10 3" "0.45 6 12 3" "0.55 4 8 3"; do
  set -- $cfg; tag="op$1_mul$2_cap$3_r$4"
  for _i in 1 2 3 4 5 6; do a=$(free -m | awk '/Mem:/{print $7}'); p=$(awk -F"[= ]" '/some/{print int($3)}' /proc/pressure/memory); [ "$a" -ge 450 ] && [ "$p" -lt 10 ] && break; sleep 10; done
  SZ_SH_OPACITY=$1 SZ_SH_MUL=$2 SZ_SH_CAP=$3 SZ_SH_RINGS=$4 blender --factory-startup -b -Y opening/Picture-02-Ravi-v1.blend -t 2 -P $W/scripts/fast_frame.py -- 783 $W/look-match-plate.png /tmp/u2/sweep/$tag.png > /tmp/u2/sweep/$tag.log 2>&1 || { echo "$tag FAIL" >> $OUT; continue; }
  echo "$tag $(cd $W; python3 scripts/look_match.py compare /tmp/u2/sweep/$tag.png look-match-cycles.png /tmp/u2/sweep/$tag look-match-plate.png 2>&1 | tail -1)" >> $OUT
done
echo DONE >> $OUT
