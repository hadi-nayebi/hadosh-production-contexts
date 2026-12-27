#!/bin/bash
cd /home/hatch/workspace/projects/section-zero-blender
for c in c01 c02 c03; do
  for try in $(seq 1 60); do
    echo "== $(TZ=America/New_York date '+%F %T') draft $c try $try"
    bash draft/render_chunk.sh u4 $c unit4-build/Picture-04-GEN-whole-retimed.blend 1950
    rc=$?
    echo "== draft $c rc $rc"
    [ $rc -ne 3 ] && break
    sleep 30
  done
done
echo DRAFTS DONE
