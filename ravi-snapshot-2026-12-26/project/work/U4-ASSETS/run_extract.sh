#!/bin/bash
# U4-ASSETS extraction session (exact command used; rewrites unit4-build/assets/u4_props.blend)
cd "$HOME/workspace/projects/section-zero-blender" || exit 2
SZ_ADMITTED=U4-ASSETS timeout 1500 flock -w 1200 render-slot/blender.lock nice -n 5 \
  "$HOME/workspace/tools/blender-4.3.2/blender" -b unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend \
  --factory-startup -t 1 --python-exit-code 1 -P unit4-build/extract_u4_props.py > work/U4-ASSETS/extract.log 2>&1
