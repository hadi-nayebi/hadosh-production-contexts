#!/bin/bash
# Run Blender -t 1 holding one of TWO shared slots (max 2 Unit 6 Blender processes at once). Max wait 120 s, then fail (no wait loops).
# usage: bl.sh <blend> <script.py> [-- args]
B=~/workspace/tools/blender-4.3.2/blender
for i in 1 2; do exec 9>/tmp/u6-bl-slot-$i.lock; if flock -n 9; then
  OPENBLAS_NUM_THREADS=1 timeout 600 $B --factory-startup -b -t 1 -Y "$1" --python-exit-code 1 -P "$2" "${@:3}"; exit $?; fi; done
exec 9>/tmp/u6-bl-slot-1.lock; flock -w 120 9 || { echo "bl.sh: no Blender slot in 120 s" >&2; exit 75; }
OPENBLAS_NUM_THREADS=1 timeout 600 $B --factory-startup -b -t 1 -Y "$1" --python-exit-code 1 -P "$2" "${@:3}"
