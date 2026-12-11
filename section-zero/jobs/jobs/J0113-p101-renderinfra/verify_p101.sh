#!/bin/bash
# P101 verify: 5 alternating-scene 2-frame checks through the fast lane on the shared warm server, each should be <30 s
# (hold incl. scene load), plus identity: 5 frames of the live scene vs the frames the OLD server drew (before/).
cd ~/workspace/section-zero/polish
J=plans/jobs/J0113-p101-renderinfra; PY=~/workspace/tools/venv-capture/bin/python; OUT=$J/verify; mkdir -p $OUT
S_WT=pipeline/wt/system/scenes/section-zero-b001-035.final.json
S_A=plans/jobs/J0100-b041-045/wt/system/scenes/section-zero-b001-035.final.json
S_B=plans/jobs/P091-galleon-circle/scn/system/scenes/section-zero-b001-035.final.json
S_C=$J/wt/system/scenes/section-zero-b001-035.final.json
i=0
for S in $S_WT $S_A $S_B $S_C $S_A; do
  i=$((i+1)); t0=$(date +%s.%N)
  RENDER_LANE=fast RENDER_FRAMES=2 tools/render_slot.sh $PY plans/jobs/J0113-p101-renderinfra/local/warm_png.py $S - --only 300,2850 --png-dir $OUT/c$i 2>&1 | grep -E "loaded|frames|waited|KILLED|error|COLD" | sed "s#^#check $i: #"
  echo "check $i wall $(python3 -c "import time;print(round(time.time()-$t0,1))") s  scene=$S"
done
RENDER_LANE=fast RENDER_FRAMES=5 tools/render_slot.sh $PY plans/jobs/J0113-p101-renderinfra/local/warm_png.py $S_WT - --only 300,2850,3600,6330,7000 --png-dir $OUT/ident 2>&1 | grep -E "loaded|frames"
for f in 00300 02850 03600 06330 07000; do cmp -s $J/before/$f.png $OUT/ident/$f.png && echo "ident $f IDENTICAL" || echo "ident $f DIFFERS"; done
