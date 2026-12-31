#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PAINT_THREADS=2
python - <<'PY'
import subprocess as sp, json
for w in json.load(open('final6/qa/assembly.json'))['windows']:
    sp.run(['bash','windows6.sh','final6/Chapter-2.blend',str(w['first']),str(w['last'])],check=True)
PY
python join6.py
python inspect_movie6.py
