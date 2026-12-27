#!/bin/bash
set -e
cd ~/workspace/projects/section-zero-blender/unit5-ravi-v2
B=~/workspace/tools/blender-4.3.2/blender
$B -b -t 1 project/Direction-05-Ravi-v2-labels.blend --python-exit-code 1 -P labels2/fix.py > labels2/fix.out 2>&1
$B -b -t 1 project/Direction-05-Ravi-v2-labels2.blend --python-exit-code 1 -P labels2/nudge.py 2>&1 | grep '^N'
$B -b -t 1 project/Direction-05-Ravi-v2-labels2.blend --python-exit-code 1 -P labels2/frames.py -- 440 500 530 730 800 > labels2/frames.out 2>&1
