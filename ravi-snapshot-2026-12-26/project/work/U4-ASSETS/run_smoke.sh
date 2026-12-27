#!/bin/bash
# U4-ASSETS link smoke (read-only, never saves)
cd "$HOME/workspace/projects/section-zero-blender" || exit 2
SZ_ADMITTED=U4-ASSETS timeout 900 flock -w 600 render-slot/blender.lock nice -n 5 \
  "$HOME/workspace/tools/blender-4.3.2/blender" -b --factory-startup -t 1 --python-exit-code 1 \
  -P unit4-build/smoke_u4_assets.py > work/U4-ASSETS/smoke.log 2>&1
