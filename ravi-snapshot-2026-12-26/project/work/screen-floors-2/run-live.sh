#!/bin/bash
# U3-SCREEN-FLOORS-2 proof run (every frame). From project root, under:
#   render-slot/cpulock --job U3-SCREEN-FLOORS-2 -- nice -n 15 bash work/screen-floors-2/run-live.sh
cd ~/workspace/projects/section-zero-blender
echo "== tests $(date)"; python3 unit3-build/test_screen_floors.py > work/screen-floors-2/test.log 2>&1; echo "rc=$? $(grep -c '^PASS' work/screen-floors-2/test.log) PASS lines; $(tail -1 work/screen-floors-2/test.log)"
echo "== census every frame (reuse reviewer tables) $(date)"
time python3 unit3-build/census_screen_floors.py work/screen-floors-2 u2gen u3v6 --reuse
echo "== mutants $(date)"
bash work/screen-floors-2/mutants.sh
echo "== done $(date)"
