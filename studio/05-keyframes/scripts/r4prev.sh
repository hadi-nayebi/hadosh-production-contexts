#!/bin/bash
# round 4 preview/final batch: r4prev.sh <script> <pct> <spp> ids...   (logs to ../frames/r4log_<id>.txt)
S=$1; P=$2; Q=$3; shift 3
cd "$(dirname "$0")"
for i in "$@"; do
  MESA_SHADER_CACHE_DISABLE=true KF=$i timeout 1500 python3.13 $S $P $Q > ../frames/r4log_$i.txt 2>&1
  echo "KF$i exit $? $(grep -c Traceback ../frames/r4log_$i.txt)" >> ../frames/r4batch.log
done
