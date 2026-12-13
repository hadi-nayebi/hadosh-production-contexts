#!/bin/bash
# Unit 7 v3: regenerate homes specs (spec_u07_v3.py, chk_u07_v3.json) and render panels ONE AT A TIME through the canonical render_slot.sh
# (L-513). P9-P20 reuse the v2 geometry (render_v2/rNN.json) with lit=True. Long timeout (machine is loaded); never drop a panel: a failed
# panel is retried once, and the final list of missing PNGs is printed.
set -u
U=~/workspace/section-zero/polish/plans/context/units/unit-07; R=$U/render_v3; B=~/workspace/tools/blender-4.2.23-linux-x64/blender
SLOT=~/workspace/section-zero/polish/tools/render_slot.sh
mkdir -p $R; cd $U && python3 spec_u07_v3.py >/dev/null
cd $R
for n in ${@:-01 02 03 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20}; do
  python3 - $n <<'PY'
import json, sys, os
n = int(sys.argv[1]); U = os.path.expanduser('~/workspace/section-zero/polish/plans/context/units/unit-07')
s = json.load(open(f'{U}/render_v3/spec_p{n:02d}.json' if n <= 8 else f'{U}/render_v2/r{n:02d}.json'))
s['lit'] = True; s['samples'] = max(20, s.get('samples', 16)) if n <= 8 else max(16, s.get('samples', 16))
json.dump(s, open(f'{U}/render_v3/r{n:02d}.json', 'w'))
PY
  for try in 1 2; do
    rm -f r$n.png
    timeout 10800 $SLOT $B -b --disable-autoexec --factory-startup -P $U/blender_u07_v3.py -- r$n.json r$n.png rt$n.json > log_r$n.txt 2>&1
    [ -s r$n.png ] && break
  done
  echo "$(date +%T) p$n $( [ -s r$n.png ] && echo ok || echo MISSING)" >> progress.txt
done
echo done > rdone
