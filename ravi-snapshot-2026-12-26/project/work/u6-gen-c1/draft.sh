#!/bin/bash
cd ~/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
echo "stage lock_wait_start $(date -Is) epoch=$(date +%s)"
exec 9>render-slot/blender.lock
flock -w 1800 9 || { echo "LOCK TIMEOUT $(date -Is)"; exit 9; }
echo "stage lock_acquired $(date -Is) epoch=$(date +%s)"
timeout 3600 $B -b unit6-build/gen/u6-gen-c1.blend -t 2 --python-exit-code 2 -P draft/draft_preset.py -s 1 -e 702 -j 3 -a -- --unit u6 --chunk c01 --step 3 --percent 40 --samples 1
echo "stage draft_rc=$? $(date -Is) epoch=$(date +%s) frames=$(ls draft/u6/c01/f_*.png 2>/dev/null | wc -l)"
timeout 600 $B -b unit6-build/gen/u6-gen-c1.blend -t 2 --python-exit-code 1 -P work/u6-gen-c1/still.py
echo "stage still_rc=$? $(date -Is) epoch=$(date +%s)"
echo "stage lock_released $(date -Is) epoch=$(date +%s)"
