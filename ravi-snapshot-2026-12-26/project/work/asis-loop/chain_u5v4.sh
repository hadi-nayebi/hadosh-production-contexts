#!/bin/bash
cd /home/hatch/workspace/projects/section-zero-blender
bash work/asis-loop/run_asis.sh unit5-build/spec work/u5-asis-4 1 810
render-slot/cpulock --critical -- bash work/asis-loop/assemble_u5v4.sh partial 2>&1 | tail -3
B=/home/hatch/workspace/tools/blender-4.3.2/blender; W=work/u5-asis-4
flock -w 1800 render-slot/blender.lock timeout 7200 $B -b $W/asis.blend -t 2 -P work/asis-loop/render_asis.py -- $W/frames 1 3380 > $W/render2.log 2>&1
echo render2 rc=$? frames=$(ls $W/frames | wc -l); date +%T
render-slot/cpulock --critical -- bash work/asis-loop/assemble_u5v4.sh full 2>&1 | tail -3
