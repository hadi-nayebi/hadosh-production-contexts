#!/bin/bash
# render the given key frames one process each (round 3); logs in frames/
cd /home/claude/q4/wt/studio/05-keyframes
for i in "$@"; do
  MESA_SHADER_CACHE_DISABLE=true timeout 900 python3.13 scripts/r3run.py $i --res ${RES:-960} > frames/kf$(printf %02d $i).log 2>&1
  echo "KF$i exit $? $(grep -h 'done' frames/kf$(printf %02d $i).log | tail -1)" >> frames/batch.log
done
echo BATCH_END >> frames/batch.log
