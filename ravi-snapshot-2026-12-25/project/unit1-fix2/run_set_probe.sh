#!/bin/bash
# RD-SET-U1 read-only probe: run ONLY when Ravi admits it to the Blender slot (Ravi takes the lock).
# Two short sessions, 1 thread, no save, no render: dump kit/workshop_set.blend and Unit 1 FIX1.
set -e
cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
D=unit1-fix2
mkdir -p $D/proof
timeout 300 $B -b kit/workshop_set.blend --factory-startup -t 1 --python-exit-code 1 \
  -P $D/set_dump.py -- $D/proof/dump-set.json 1 > $D/proof/dump-set.log 2>&1
grep "SET DUMP OK" $D/proof/dump-set.log
timeout 400 $B -b unit1-final/Atelier-Ravi-FIX1.blend --factory-startup -t 1 --python-exit-code 1 \
  -P $D/set_dump.py -- $D/proof/dump-fix1.json 1,300,700,1016,1100,1356 > $D/proof/dump-fix1.log 2>&1
grep "SET DUMP OK" $D/proof/dump-fix1.log
echo "SET PROBE OK"
