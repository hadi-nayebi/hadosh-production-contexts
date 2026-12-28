#!/bin/bash
cd "$(dirname "$0")"
export MESA_SHADER_CACHE_DISABLE=true
O=../renders/rr
run(){ echo "=== $*" >> $O/log.txt; python3.13 rr_test.py "$@" 2>&1 | grep -E "STATS|RENDER|KEYVIS|AOVIS|^CPU|Traceback|Error" >> $O/log.txt; }
run paint $O/g_paint_baked_shadow_ao.png --keyvis --aovis
run paint $O/g2_paint_baked_imagetex.png --keyvis --aovis --image-tex
echo DONE3 >> $O/log.txt
