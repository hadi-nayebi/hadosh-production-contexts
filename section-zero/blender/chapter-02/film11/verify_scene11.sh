#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
flags=(-b -t 1 --factory-startup --disable-autoexec final11/Chapter-2.blend --python-exit-code 1)
blender "${flags[@]}" -P inspect11.py -- final11/qa/scene.json
blender "${flags[@]}" -P motion11.py
