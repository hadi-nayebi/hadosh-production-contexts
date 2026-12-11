#!/bin/bash
# J0041: tray stills, 2 per render_slot hold (~47 s/still measured at overhead, smaller later) -> hold <= 120 s.
cd ~/workspace/section-zero/polish/plans/jobs/J0041-tilt16b
B=~/workspace/tools/blender-4.2.23-linux-x64/blender
P=$(python3 -c "import json;print(','.join(str(x) for x in json.load(open('poses.json'))['p']))")
IFS=, read -ra PS <<< "$P"
for ((j=${1:-0}; j<${#PS[@]}; j+=2)); do
  a=$j; b=$((j+1)); ps=${PS[$a]}; ns=$(printf 'tray-%02d' $a)
  if [ $b -lt ${#PS[@]} ]; then ps="$ps,${PS[$b]}"; ns="$ns,$(printf 'tray-%02d' $b)"; fi
  if [ -f raw/$(printf 'tray-%02d' $a).png ] && { [ $b -ge ${#PS[@]} ] || [ -f raw/$(printf 'tray-%02d' $b).png ]; }; then continue; fi
  python3 mkjobs.py work/jobs_tray_$a.json $ps $ns
  S=$(TZ=America/New_York date '+%F %T')
  ~/workspace/section-zero/polish/tools/render_slot.sh $B -b -Y ~/workspace/section-zero/assets-intake/oned/Stoneware-Tray.blend --python $PWD/tray_bl.py -- $PWD/raw render $PWD/work/jobs_tray_$a.json 24 > work/tray_$a.log 2>&1
  E=$(TZ=America/New_York date '+%F %T')
  echo "$S|$E|tray $ns|rc=$?" >> work/chunks.log
done
echo DONE >> work/chunks.log
