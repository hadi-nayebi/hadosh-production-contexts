#!/bin/bash
# one slot hold: FIX1 (makes boxes) then FINAL (same boxes); checkpointed per frame on disk
cd ~/workspace/projects/section-zero-blender/render-s1-u1
B=~/workspace/tools/blender-4.3.2/blender
A=81 BB=1121
A=$A B=$BB OUT=frames/fix BOXES=boxes.json MAKEBOX=1 RESUME=1 nice -n 19 $B -b ../unit1-final/Atelier-Ravi-FIX1.blend -t 2 --python crop2.py > logs/render-fix.log 2>&1 || exit 11
A=$A B=$BB OUT=frames/final BOXES=boxes.json RESUME=1 nice -n 19 $B -b ../unit1-final/Atelier-Ravi-FINAL.blend -t 2 --python crop2.py > logs/render-final.log 2>&1 || exit 12
echo OK
