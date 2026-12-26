#!/bin/bash
# INV-U1 read-only dump: run ONLY when Ravi admits it to the Blender slot.
# Ravi runs:  flock -w 600 render-slot/blender.lock unit1-inventory/inv_method/run_dump.sh   (from project root)
# Two short Blender sessions back to back, 1 thread, no save, no render. Then builds the inventory.
set -e
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
D=unit1-inventory/inv_method
for s in FINAL FIX1; do
  timeout 300 $B -b unit1-final/Atelier-Ravi-$s.blend --factory-startup -t 1 --python-exit-code 1 \
    -P $D/dump_build.py -- $D/dump-$s.json > $D/dump-$s.log 2>&1
  grep "INV DUMP OK" $D/dump-$s.log
done
python3 $D/build_inv.py && echo "INV BUILD OK"
