#!/bin/bash
# run_asis.sh <specdir> <workdir> <f0> <f1> : as-is build (skips listed) + draft render, one Blender slot.
set -u; cd /home/hatch/workspace/projects/section-zero-blender
SPEC=$1; W=$2; F0=$3; F1=$4; B=/home/hatch/workspace/tools/blender-4.3.2/blender; mkdir -p $W
date +%T; flock -w 1200 render-slot/blender.lock timeout 1200 $B -b --factory-startup -t 2 -P work/u4-asis/build_asis.py -- $SPEC $W/asis.blend ${RANGE_ARG:-} > $W/build.log 2>&1
grep -E "ASIS SKIPPED|BUILD SAVED" $W/build.log | cut -c1-200; [ -f $W/asis.blend ] || { echo NO BLEND; exit 1; }
date +%T; flock -w 1200 render-slot/blender.lock timeout 7200 $B -b $W/asis.blend -t 2 -P work/asis-loop/render_asis.py -- $W/frames $F0 $F1 > $W/render.log 2>&1
echo render rc=$? frames=$(ls $W/frames | wc -l); date +%T
