#!/usr/bin/env bash
# Use an extracted working package. This is deliberately a fresh run.
set -euo pipefail
cd "$(dirname "$0")"
if [[ -e frames || -e times.log ]]; then
    echo 'Use a fresh working directory to keep the timing and pictures separate.' >&2
    exit 1
fi
mkdir -p frames/1 frames/2
time blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python render.py
time bash assemble.sh clean
python3 rings.py
time bash assemble.sh review
python3 check.py clean
python3 check.py review
