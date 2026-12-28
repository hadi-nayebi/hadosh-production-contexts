#!/bin/bash
cd "$(dirname "$0")"
export MESA_SHADER_CACHE_DISABLE=true
O=../renders/cloud; mkdir -p $O; rm -f $O/log.txt
for p in face three4 under top seed film rain; do
  python3.13 cloud_sheet.py $p $O/$p.png 2>&1 | grep -E "STATS|^CPU|Traceback|Error:" >> $O/log.txt
done
echo DONE >> $O/log.txt
