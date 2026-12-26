#!/bin/bash
# Run only when Ravi admits this session to the Blender slot (holds the lock for its whole run).
cd ~/workspace/projects/section-zero-blender
exec flock -w 5400 render-slot/blender.lock timeout 2400 nice -n 5 ~/workspace/tools/blender-4.3.2/blender -b --factory-startup -y -t 2 --python-exit-code 1 -P origin-grid/stability/cycles-u56/lean/native_bench.py -- origin-grid/stability/cycles-u56/lean/out > origin-grid/stability/cycles-u56/lean/run.log 2>&1
