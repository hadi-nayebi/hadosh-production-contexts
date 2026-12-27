#!/bin/bash
# U5-PHOTO-REEXPOSE: re-expose B040 print from the Unit 4 GEN C1 blend (blender.lock only, never saves)
cd /home/hatch/workspace/projects/section-zero-blender
flock -w 1800 render-slot/blender.lock timeout 600 ~/workspace/tools/blender-4.3.2/blender -b unit4-build/Picture-04-GEN-c01.blend --factory-startup -t 2 --python-exit-code 1 -P work/u5-photo-reexpose/photo_reexpose_u4.py -- --out-dir work/u5-photo-reexpose
