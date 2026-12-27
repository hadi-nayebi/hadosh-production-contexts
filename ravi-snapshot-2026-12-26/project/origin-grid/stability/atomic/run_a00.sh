#!/bin/bash
# A00 — Unit 5 v7 base (3236 f) on the FIXED A00c timemap (timewarp.py, camera-only clock 1593-1831),
# then dump the camera f1-3236 for A00-cam. Run inside the render-slot queue (SLOT runner holds the lock)
# or standalone (one bounded flock wait). Refuses to overwrite an existing base.
cd /home/hatch/workspace/projects/section-zero-blender
OUT=unit5-ravi-v2/project/Direction-05-Ravi-v7-base-3236.blend
MAP=origin-grid/grammar/u5-timemap-v7.json
REP=origin-grid/stability/atomic/a00-report.json
CAM=origin-grid/stability/u5-camera-v7fixed.json
LOG=origin-grid/stability/atomic/a00.log
[ -e "$OUT" ] && { echo "REFUSE: $OUT exists, not overwriting"; exit 3; }
[ -e "$CAM" ] && { echo "REFUSE: $CAM exists, not overwriting"; exit 3; }
grep -q "from timewarp import" origin-grid/grammar/u5_timemap.py || { echo "u5_timemap.py is not the A00c version"; exit 3; }
python3 -c "import json;m=json.load(open('$MAP'));p=list(m.get('prefix_anchors',{}));assert p==['Camera'], p" || exit 3
echo "QUEUE $(date +%FT%T%z) map $(sha256sum $MAP | cut -c1-16) timemap $(sha256sum origin-grid/grammar/u5_timemap.py | cut -c1-16)" >> $LOG
RUN="echo \"SLOT_ACQUIRED \$(date +%FT%T.%N%z) \$(date +%s.%N)\" >> $LOG
  A00_CAM_DUMP=$CAM timeout 600 /home/hatch/workspace/tools/blender-4.3.2/blender -b unit5-ravi-v2/project/Direction-05-Ravi-v6.blend -t 2 --python-exit-code 1 -P origin-grid/stability/atomic/a00_timed.py -- $MAP $OUT $REP >> $LOG 2>&1
  rc=\$?; echo \"BLENDER_EXIT \$rc \$(date +%FT%T.%N%z) \$(date +%s.%N)\" >> $LOG; exit \$rc"
if [ -n "$SLOT_HELD" ]; then bash -c "$RUN"; rc=$?
else flock -w 1500 -E 75 /home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock bash -c "$RUN"; rc=$?; fi
echo "A00_EXIT $rc $(date +%FT%T%z)" >> $LOG
[ $rc -eq 0 ] && { [ -s "$OUT" ] && [ -s "$CAM" ] || { echo "missing output"; rc=4; }; }
[ $rc -eq 0 ] && sha256sum "$OUT" "$CAM" >> $LOG
tail -5 $LOG; exit $rc
