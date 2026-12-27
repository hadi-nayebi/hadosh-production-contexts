#!/bin/bash
# RENDER-SPEED single admitted session. Ravi admits; bounded lock wait, hard cap 900 s, no wait loops.
cd ~/workspace/projects/section-zero-blender
flock -w 1800 render-slot/blender.lock timeout 900 ~/workspace/tools/blender-4.3.2/blender -b --factory-startup -t 2 \
  --python origin-grid/stability/render-speed/speed_test.py > origin-grid/stability/render-speed/run.log 2>&1
echo EXIT $? >> origin-grid/stability/render-speed/run.log
