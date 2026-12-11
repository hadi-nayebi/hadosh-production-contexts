#!/bin/bash
# J0041: book stills via book_bl.py, CH stills per render_slot hold (measured on the first chunk).
cd ~/workspace/section-zero/polish/plans/jobs/J0041-tilt16b
B=~/workspace/tools/blender-4.2.23-linux-x64/blender; CH=${CH:-3}
for ((a=${1:-0}; a<41; a+=CH)); do
  python3 -c "import json;j=json.load(open('work/jobs_book.json'));json.dump(j[$a:$a+$CH],open('work/jobs_book_$a.json','w'))"
  S=$(TZ=America/New_York date '+%F %T'); SE=$(date +%s)
  ~/workspace/section-zero/polish/tools/render_slot.sh $B -b -Y --python $PWD/book_bl.py -- $PWD/raw $PWD/work/jobs_book_$a.json > work/book_$a.log 2>&1; rc=$?
  E2=$(TZ=America/New_York date '+%F %T'); EE=$(date +%s); D=$((EE-SE))
  echo "$S|$E2|book $a+$CH|rc=$rc" >> work/chunks.log
  printf '| 12-11 %s\u2013%s | BL-S | J0041 book stills book-%02d..%02d (%d stills) | %d:%02d | 99156251 | plans/jobs/J0041-tilt16b/raw/ |\n' "${S:11}" "${E2:11}" $a $((a+CH-1)) $CH $((D/60)) $((D%60)) >> ~/workspace/section-zero/polish/TIMINGS.md
  [ -n "$ONCE" ] && break
done
