#!/bin/bash
set -u; cd /home/hatch/workspace/projects/section-zero-blender
B=/home/hatch/workspace/tools/blender-4.3.2/blender
echo "chain start $(date +%T) waiting for blender.lock"
flock -w 7200 render-slot/blender.lock bash -c '
set -x
B=/home/hatch/workspace/tools/blender-4.3.2/blender
SZ_ADMITTED=U5-PROPS-LIB timeout 1200 $B -b unit5-build/ref/u5-v7-build-ref.blend --factory-startup -t 2 --python-exit-code 1 -P unit5-build/extract_u5_props.py
echo "props rc=$?"
timeout 1200 $B -b --factory-startup -t 2 -P work/u4-asis/build_asis.py -- unit5-build/spec work/u5-photo-fix/build/asis.blend > work/u5-photo-fix/build/build.log 2>&1
echo "build rc=$?"
timeout 1200 $B -b work/u5-photo-fix/build/asis.blend --factory-startup -t 2 --python-exit-code 1 -P work/u5-photo-fix/stills.py
echo "stills rc=$?"
'
echo "chain done $(date +%T)"
grep -E "ASIS PHOTO|ASIS SKIPPED|BUILD SAVED" work/u5-photo-fix/build/build.log 2>/dev/null | cut -c1-220
