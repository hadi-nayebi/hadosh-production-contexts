#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PAINT_THREADS=2
mkdir -p final5/sound final5/qa
python score5.py > final5/sound/voice.log
python makebed5.py 780
python mix5.py
python analysis5.py
blender -b -t 1 --factory-startup --disable-autoexec rev/Chapter-2.blend --python-exit-code 1 -P chapter5.py
blender -b -t 1 --factory-startup --disable-autoexec final5/Chapter-2.blend --python-exit-code 1 -P geometry5.py
blender -b -t 1 --factory-startup --disable-autoexec final5/Chapter-2.blend --python-exit-code 1 -P inspect5.py -- final5/qa/scene.json
