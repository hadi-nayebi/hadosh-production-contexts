#!/bin/bash
set -u; cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender; W=work/u4-asis; F=$W/frames
date +%T; flock -w 900 render-slot/blender.lock timeout 900 $B -b --factory-startup -t 2 -P $W/build_asis.py -- unit4-build/spec $W/u4-c1-asis.blend --range 1-680 > $W/build.log 2>&1
grep -E "ASIS SKIPPED|SAVED" $W/build.log; [ -f $W/u4-c1-asis.blend ] || { echo NO BLEND; exit 1; }
date +%T; flock -w 900 render-slot/blender.lock timeout 1500 $B -b $W/u4-c1-asis.blend -t 2 -P work/asis-loop/render_asis.py -- $F 1 680 > $W/render.log 2>&1
echo render rc=$?; ls $F | wc -l; date +%T
