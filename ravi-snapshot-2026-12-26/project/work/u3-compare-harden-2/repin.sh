#!/bin/bash
# U3-COMPARE-HARDEN-2 honest re-pin: unit + c01-c06, traced runs only.
set -e
cd ~/workspace/projects/section-zero-blender
python3 draft/pin_compare.py u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen gen v6 U3-COMPARE --by U3-COMPARE-HARDEN-2 --write
python3 draft/pin_compare.py u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen gen v6 U3-COMPARE --by U3-COMPARE-HARDEN-2 --chunk c01 --write
for c in c02 c03 c04 c05 c06; do
  python3 draft/pin_compare.py u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-$c gen v6 U3-COMPARE --by U3-COMPARE-HARDEN-2 --chunk $c --write
done
echo ALL-PINS-OK
