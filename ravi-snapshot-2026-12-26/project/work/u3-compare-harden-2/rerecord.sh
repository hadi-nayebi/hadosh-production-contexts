#!/bin/bash
# U3-COMPARE-HARDEN-2 re-record every-frame-compare for c01-c06.
set -e
cd ~/workspace/projects/section-zero-blender
for c in c01 c02 c03 c04 c05 c06; do
  echo "== $c"
  python3 draft/film_gate.py record u3 $c every-frame-compare
done
echo ALL-RERECORD-OK
