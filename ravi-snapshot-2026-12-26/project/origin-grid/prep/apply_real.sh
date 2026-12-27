#!/bin/sh
# REHEARSED real run - only after Hadi says yes to the placement sheet. Bakes the grid into the real
# scenes (U5 v5 from v4, U6 v4 from v3b), purges, saves compressed, probes, then full renders.
set -e
cd /home/hatch/workspace/projects/section-zero-blender
LOCK=/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
B=~/workspace/tools/blender-4.3.2/blender
flock -w 60 $LOCK $B -b unit5-ravi-v2/project/Direction-05-Ravi-v4.blend --python-exit-code 1 -P origin-grid/prep/bake_u5.py -- unit5-ravi-v2/project/Direction-05-Ravi-v5.blend - --real
flock -w 60 $LOCK $B -b unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v3b.blend --python-exit-code 1 -P origin-grid/prep/bake_u6.py -- unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v4.blend - --real
flock -w 60 $LOCK $B -b unit5-ravi-v2/project/Direction-05-Ravi-v5.blend --python-exit-code 1 -P cut17-prep/rollout/risks/probe.py
flock -w 60 $LOCK $B -b unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v4.blend --python-exit-code 1 -P cut17-prep/rollout/risks/probe.py
flock -w 60 $LOCK $B -b unit5-ravi-v2/project/Direction-05-Ravi-v5.blend -t 1 --python-exit-code 1 -P origin-grid/review-kit-final/check_masks.py -- U5 origin-grid/prep/masks-u5-real.json
flock -w 60 $LOCK $B -b unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v4.blend -t 1 --python-exit-code 1 -P origin-grid/review-kit-final/check_masks.py -- U6 origin-grid/prep/masks-u6-real.json
ls -la unit5-ravi-v2/project/Direction-05-Ravi-v5.blend unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v4.blend
unit5-ravi-v2/flicker/render_v4_full.sh unit5-ravi-v2/project/Direction-05-Ravi-v5.blend unit5-ravi-v2/deliver/Unit-05-Ravi-v5.mp4
unit6-ravi-v2/flicker/render_v3_full.sh unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v4.blend unit6-ravi-v2/deliver/Unit-06-Ravi-v4.mp4
