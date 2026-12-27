#!/bin/bash
# Real grid bakes after Hadi's OK (Dec 23, 21:29 EST). Replaces prep/apply_real.sh's bake half:
#  - Unit 5: B040 re-exposure (faded Unit 4 v4) swapped in + photo-02 underlines refit, THEN grid bake, one session.
#  - mask gate (check_masks_gate.py exits 3 if any visible inner step > 0.15; proven on the INNER_SEGS=4 scratch).
#  - probe.py on each real scene. Stops at the first failure (set -e). Each Blender entry under flock -w 60.
set -euo pipefail
cd /home/hatch/workspace/projects/section-zero-blender
LOCK=render-slot/blender.lock; B=~/workspace/tools/blender-4.3.2/blender; BF=origin-grid/build-final
U5IN=unit5-ravi-v2/project/Direction-05-Ravi-v4.blend; U5=unit5-ravi-v2/project/Direction-05-Ravi-v5.blend
U6IN=unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v3b.blend; U6=unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v4.blend
log(){ echo "[$(date +%H:%M:%S)] $*"; }
for step in ${*:-selftest u5bake u5gate u5probe u6bake u6gate u6probe}; do case $step in
selftest) log selftest; flock -w 60 $LOCK $B -b --factory-startup -t 2 --python-exit-code 1 -P kit/selftest_origin_grid.py -- $BF/selftest > $BF/selftest.log 2>&1; python3 -c "import json;r=json.load(open('$BF/selftest/results.json'));print({k:r[k] for k in r if 'pass' in k or 'worst' in k})" ;;
u5bake) log u5bake; B040_PNG=$PWD/unit5-ravi-v2/photos/B040-exposure-v3.png flock -w 60 $LOCK $B -b $U5IN -t 2 --python-exit-code 1 \
          -P $BF/swap_b040.py -P origin-grid/prep/bake_u5.py -- $U5 $BF/proofs-u5 --real > $BF/u5bake.log 2>&1; grep -E "B040 SWAPPED|UNDERLINES|EVENT|BAKE U5 DONE" $BF/u5bake.log | cut -c1-400 ;;
u5gate) log u5gate; flock -w 60 $LOCK $B -b $U5 -t 1 --python-exit-code 1 -P $BF/check_masks_gate.py -- U5 $BF/masks-u5-real.json > $BF/u5gate.log 2>&1; grep -E "MASKCHECK U5|MASKGATE" $BF/u5gate.log | cut -c1-300 ;;
u5probe) log u5probe; flock -w 60 $LOCK $B -b $U5 --python-exit-code 1 -P cut17-prep/rollout/risks/probe.py > $BF/u5probe.log 2>&1; tail -5 $BF/u5probe.log ;;
u6bake) log u6bake; flock -w 60 $LOCK $B -b $U6IN -t 2 --python-exit-code 1 -P origin-grid/prep/bake_u6.py -- $U6 $BF/proofs-u6 --real > $BF/u6bake.log 2>&1; grep -E "EVENT|BAKE U6 DONE" $BF/u6bake.log | cut -c1-400 ;;
u6gate) log u6gate; flock -w 60 $LOCK $B -b $U6 -t 1 --python-exit-code 1 -P $BF/check_masks_gate.py -- U6 $BF/masks-u6-real.json > $BF/u6gate.log 2>&1; grep -E "MASKCHECK U6|MASKGATE" $BF/u6gate.log | cut -c1-300 ;;
u6probe) log u6probe; flock -w 60 $LOCK $B -b $U6 --python-exit-code 1 -P cut17-prep/rollout/risks/probe.py > $BF/u6probe.log 2>&1; tail -5 $BF/u6probe.log ;;
esac; done
ls -la $U5 $U6 2>/dev/null; log ALL BAKES DONE
