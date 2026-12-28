#!/bin/bash
cd "$(dirname "$0")"
export MESA_SHADER_CACHE_DISABLE=true
O=../renders/rr
run(){ echo "=== $*" >> $O/log.txt; python3.13 rr_test.py "$@" 2>&1 | grep -E "STATS|RENDER|KEYVIS|Traceback|Error" >> $O/log.txt; }
run paint $O/d2_paint_keyvis_ao4.png --keyvis --ao 4 --save $O/rr_paint.blend
run paint $O/d3_paint_flattex_keyvis_ao4.png --keyvis --ao 4 --flat-tex
echo DONE2 >> $O/log.txt
