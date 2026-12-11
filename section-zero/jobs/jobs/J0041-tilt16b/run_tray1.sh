#!/bin/bash
# J0041: tray stills, 1 per render_slot hold (2 per hold measured 121-192 s under load = OVER-HOLD)
cd ~/workspace/section-zero/polish/plans/jobs/J0041-tilt16b
B=~/workspace/tools/blender-4.2.23-linux-x64/blender
P=$(python3 -c "import json;print(','.join(str(x) for x in json.load(open('poses.json'))['p']))")
IFS=, read -ra PS <<< "$P"
for ((j=${1:-0}; j<${#PS[@]}; j+=1)); do
  a=$j; b=99; ps=${PS[$a]}; ns=$(printf 'tray-%02d' $a)
  if [ $b -lt ${#PS[@]} ]; then ps="$ps,${PS[$b]}"; ns="$ns,$(printf 'tray-%02d' $b)"; fi
  if [ -f raw/$(printf 'tray-%02d' $a).png ] && { [ $b -ge ${#PS[@]} ] || [ -f raw/$(printf 'tray-%02d' $b).png ]; }; then continue; fi
  python3 mkjobs.py work/jobs_tray_$a.json $ps $ns
  S=$(TZ=America/New_York date '+%F %T'); SE=$(date +%s)
  ~/workspace/section-zero/polish/tools/render_slot.sh $B -b -Y ~/workspace/section-zero/assets-intake/oned/Stoneware-Tray.blend --python $PWD/tray_bl.py -- $PWD/raw render $PWD/work/jobs_tray_$a.json 24 > work/tray_$a.log 2>&1
  E=$(TZ=America/New_York date '+%F %T'); EE=$(date +%s); D=$((EE-SE))
  echo "$S|$E|tray $ns|rc=$?" >> work/chunks.log
  printf '| 12-11 %s\u2013%s | BL-S | J0041 tray still %s | %d:%02d | 99156251 | plans/jobs/J0041-tilt16b/raw/ |\n' "${S:11}" "${E:11}" "$ns" $((D/60)) $((D%60)) >> ~/workspace/section-zero/polish/TIMINGS.md
done
echo DONE >> work/chunks.log
