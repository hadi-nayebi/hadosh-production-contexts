#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PAINT_THREADS=2
mkdir -p final6/qa final6/sound final6/preview
python -B proof6.py
python -B voice6.py
python -B mix6.py
bash study6.sh

bash verify6.sh
blender -b -t 1 --factory-startup --disable-autoexec final6/Chapter-2.blend --python-exit-code 1 -P motioncheck6.py
blender -b -t 1 --factory-startup --disable-autoexec --python-exit-code 1 -P scope6.py
python - <<'PY'
from pathlib import Path as P
import hashlib,json
h=hashlib.sha256(P('final6/Chapter-2.blend').read_bytes()).hexdigest()
assert json.load(open('final6/qa/geometry.json'))['scene_sha256']==h
assert json.load(open('final6/qa/scene.json'))['exit']['scene_sha256']==h
print('Verified rebuilt scene and coordinates')
PY
