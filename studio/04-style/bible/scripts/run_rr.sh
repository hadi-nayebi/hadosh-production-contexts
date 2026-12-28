#!/bin/bash
# render-rule test batch: every rule at 1920x1080, cold + warm, one at a time (no CPU contention)
cd "$(dirname "$0")"
export MESA_SHADER_CACHE_DISABLE=true
O=../renders/rr
run(){ echo "=== $*" >> $O/log.txt; python3.13 rr_test.py "$@" 2>&1 | grep -E "STATS|RENDER|Traceback|Error:" >> $O/log.txt; }
run emit  $O/a2_emit.png
run real  $O/a1_real.png
run real  $O/a1_real_oidn.png --denoise
run paint $O/d_paint.png
run toon  $O/e_toon.png
run toon  $O/e_toon_oidn.png --denoise
run paint $O/f_paint_kuwahara.png --kuwahara 6
run eevee $O/c_eevee.png
echo DONE >> $O/log.txt
