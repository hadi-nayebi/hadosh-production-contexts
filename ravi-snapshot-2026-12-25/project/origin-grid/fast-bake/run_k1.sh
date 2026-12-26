#!/bin/bash
# K1 real-Blender check of kit rect_cache (fast bake). Takes the render slot with ONE bounded wait.
# Expected slot time ~5-6 min (2 bakes x 64 computed frames at ~2 s + 2 snapshots + load). Exit 75 = slot busy.
cd /home/hatch/workspace/projects/section-zero-blender || exit 1
cp unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5.pre-rebake17.blend /tmp/k1-u6v5-copy.blend || exit 1
flock -w 1800 -E 75 render-slot/blender.lock bash -c '
  cd /home/hatch/workspace/projects/section-zero-blender || exit 1
  echo "K1 slot acquired $(TZ=America/New_York date "+%Y-%m-%d %H:%M:%S %Z")"
  timeout 600 ~/workspace/tools/blender-4.3.2/blender -b /tmp/k1-u6v5-copy.blend -t 2 \
      -P origin-grid/fast-bake/k1_check.py
  rc=$?
  echo "K1 blender rc=$rc $(TZ=America/New_York date "+%Y-%m-%d %H:%M:%S %Z")"
  exit $rc
' 2>&1 | tee origin-grid/fast-bake/k1.log
rc=${PIPESTATUS[0]}
rm -f /tmp/k1-u6v5-copy.blend
exit $rc
