#!/bin/bash
# U6-final chain (Dec 24, 2026): B11 (fade-skip) -> rebake (#14/#17, rect_cache) -> motion audit --dump.
# Each Blender call takes its own bounded flock on the render slot; never overwrites inputs.
R=/home/hatch/workspace/projects/section-zero-blender; P=$R/unit6-ravi-v2/v5-prep; cd $P
BL=$HOME/workspace/tools/blender-4.3.2/blender; LOCK=$R/render-slot/blender.lock; LG=atomic/logs
step(){ local name=$1; shift; echo "QUEUE_AT $(date +%T)" > $LG/U6final-$name.log
  flock -E 75 -w 3600 $LOCK bash -c 'echo "SLOT_AT $(date +%T)"; "$@"; echo "RC $? END_AT $(date +%T)"' _ "$@" >> $LG/U6final-$name.log 2>&1
  grep -q "^RC 0 " $LG/U6final-$name.log; }
if [ ! -e Direction-06-Ravi-v5c-edits.blend ]; then
  step b11 env B_SAVE=$P/Direction-06-Ravi-v5c-edits.blend $BL -b Direction-06-Ravi-v5-s3-b13.blend -t 2 --python-exit-code 1 --python atomic/b11_drum_world.py || { echo B11 FAILED; exit 1; }
fi
mkdir -p rebake-v5c audit-v5c
TO=900   # last run: 7.4 min slot work (339 s bake + save + probes); estimate prints 629 s at 1.17 s/f, too tight
if [ ! -e Direction-06-Ravi-v5c-baked.blend ]; then
  step rebake env S_PER_FRAME=1.17 timeout ${TO%.*} $BL -b Direction-06-Ravi-v5c-edits.blend -t 2 --python-exit-code 1 -P rebake_u6_17.py -- $P/Direction-06-Ravi-v5c-baked.blend $P/rebake-v5c || { echo REBAKE FAILED; exit 1; }
fi
grep -q "REBAKE17 PASS" $LG/U6final-rebake.log || { echo REBAKE NOT PASS; exit 1; }
step audit $BL -b Direction-06-Ravi-v5c-baked.blend -t 2 --python $R/origin-grid/stability/motion_audit.py -- --frames 1-2346 --preset u6 --out $P/audit-v5c/audit.json --dump $P/audit-v5c/dump.json
echo "CHAIN DONE $(date +%T)"
