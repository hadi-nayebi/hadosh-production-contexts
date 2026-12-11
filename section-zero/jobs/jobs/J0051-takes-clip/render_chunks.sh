#!/bin/bash
# fast-lane chunks of <=40 frames (heavy lane starved by a re-queuing Blender job)
J=~/workspace/section-zero/polish/plans/jobs/J0051-takes-clip
cd ~/workspace/section-zero/polish/pipeline/wt; export CHROME_BIN=/opt/hatch/bin/hatch-chromium-sandbox
FPS=24; STEP=$(python3 -c "print(39/24)")
for ex in "B015 75.0 85.5" "B027 164.0 176.0" "B030 186.3 198.5"; do
  set -- $ex; name=$1; a=$2; b=$3; i=0; t=$a
  while python3 -c "import sys;sys.exit(0 if $t < $b-1e-6 else 1)"; do
    e=$(python3 -c "print(min($t+$STEP,$b))")
    out=$J/chunks/${name}_$(printf %02d $i).mp4
    [ -s $out ] || RENDER_LANE=fast ~/workspace/section-zero/polish/tools/render_slot.sh ~/workspace/tools/venv-capture/bin/python system/capture/review.py $J/scenes/section-zero-b001-035.final.json --time $t $e --fps $FPS --scale 0.5 --no-audio --tag "PREVIEW — new takes, not live" -o $out >> $J/chunks.log 2>&1 || echo "FAIL $out" >> $J/chunks.log
    t=$e; i=$((i+1))
  done
done
echo DONE >> $J/chunks.log
