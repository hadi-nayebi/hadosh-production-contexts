#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p final11/{qa,sound,windows}
blender -b -t 1 --factory-startup --disable-autoexec final6/Chapter-2.blend --python-exit-code 1 -P chapter11.py
