#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PAINT_THREADS=${PAINT_THREADS:-2}
file="$1"; shift
blender -b -t 1 --factory-startup --disable-autoexec "$file" --python-exit-code 1 -P r3/project.py -- "$@"
