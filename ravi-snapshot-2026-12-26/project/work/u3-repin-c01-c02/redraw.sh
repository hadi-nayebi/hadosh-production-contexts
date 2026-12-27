#!/bin/bash
cd ~/workspace/projects/section-zero-blender || exit 2
for c in c03 c01 c02; do
  deadline=$(( $(date +%s) + 2700 ))
  while :; do
    echo "TRY $c $(date '+%F %T %Z')"
    bash draft/render_chunk.sh u3 $c unit3-build/Picture-03-GEN-$c.blend 4084
    rc=$?
    echo "RESULT $c rc=$rc $(date '+%F %T %Z')"
    [ $rc -eq 0 ] && break
    [ $rc -eq 3 ] || exit $rc
    [ $(date +%s) -lt $deadline ] || { echo "WAIT TIMEOUT $c"; exit 5; }
    sleep 20
  done
done
echo "ALL REDRAWN $(date '+%F %T %Z')"
