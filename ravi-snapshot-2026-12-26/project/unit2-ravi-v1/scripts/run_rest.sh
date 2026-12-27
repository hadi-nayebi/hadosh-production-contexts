#!/bin/bash
# Everything still to render for Unit 2 v1, strictly one Blender job at a time, -t 2, each gated on >= 1500 MB available.
W=~/workspace/projects/section-zero-blender/unit2-ravi-v1; cd $W; export PATH=~/workspace/tools/blender-4.3.2:$PATH
gate(){ for _i in 1 2 3 4 5 6; do a=$(free -m | awk '/Mem:/{print $7}'); p=$(awk -F"[= ]" '/some/{print int($3)}' /proc/pressure/memory); [ "$a" -ge 450 ] && [ "$p" -lt 10 ] && break; sleep 10; done; }
R=work/project/opening/fast/raster.cpp
if [ ! -s logs/look_sweep2.json ]; then
  gate; cp scripts/raster_tunable.cpp $R; t0=$(date +%s)
  SWEEP_GRID='[[0.8,1.0],[60,200,600],[4,8,14],[1,2]]' blender --factory-startup -b -Y work/project/opening/Picture-02-Ravi-v1.blend -t 2 -P scripts/look_sweep.py -- 783 look-match-plate.png look-match-cycles.png logs/look_sweep2.json > /tmp/u2/sweep2.log 2>&1
  echo "sweep2 $(( $(date +%s)-t0 ))s"; cp scripts/raster_cut13.cpp $R
  python3 scripts/look_sweep_score.py logs/look_sweep2.json look-match-plate.png look-match-cycles.png > logs/look_sweep2.txt
fi
cmp -s scripts/raster_cut13.cpp $R || { echo "raster not Cut 13"; exit 2; }
bash scripts/render_segments_pass4.sh; echo "pass4 rc $?"
python3 scripts/assemble_v1.py
