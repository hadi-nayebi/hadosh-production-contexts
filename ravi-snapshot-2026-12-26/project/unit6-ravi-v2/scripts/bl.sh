#!/bin/bash
# Run Blender -t 1 holding the ONE global rollout Blender slot (dashboard order 16:45 EST).
# Max wait 60 s per try, then fail with 75 so the caller does code work and retries (never a wait loop).
# usage: bl.sh <blend> <script.py> [-- args]
B=~/workspace/tools/blender-4.3.2/blender
LOCK=~/workspace/projects/section-zero-blender/render-slot/blender.lock
mkdir -p "$(dirname "$LOCK")"
exec 9>"$LOCK"
flock -w 60 9 || { echo "bl.sh: global Blender slot busy (60 s); do code work and retry" >&2; exit 75; }
OPENBLAS_NUM_THREADS=1 timeout 600 $B --factory-startup -b -t 1 -Y "$1" --python-exit-code 1 -P "$2" "${@:3}"
