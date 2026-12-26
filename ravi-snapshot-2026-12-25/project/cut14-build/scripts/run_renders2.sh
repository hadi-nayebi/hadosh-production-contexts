#!/bin/bash
set -e
P=$HOME/workspace/projects/section-zero-blender; W=$P/work/cut14; C=$P/cut14-build; B=$HOME/workspace/tools/blender-4.3.2/blender
cd $W
CACHE=$C/u2cache UNIT=2 VIEWS=1,2,3,4,5,6,7,8,9,10 $B --factory-startup -b -Y unit-01/Atelier.blend --python-exit-code 1 -P backdrop.py > $C/logs/u2_bg2.log 2>&1
LO=1 HI=10 CACHE=$C/u2cache OUT=u2_1_10.mp4 $B --factory-startup -b -Y opening/Picture-02.blend --python-exit-code 1 -P opening/film.py > $C/logs/u2_actor2.log 2>&1
echo U2DONE >> $C/logs/status2
CACHE=$C/u4cache UNIT=4 VIEWS=$(seq -s, 50 97) $B --factory-startup -b -Y unit-01/Atelier.blend --python-exit-code 1 -P backdrop.py > $C/logs/u4_bg2.log 2>&1
CACHE=$C/u4cache UNIT=4 VIEWS=$(seq -s, 1788 1887) $B --factory-startup -b -Y unit-01/Atelier.blend --python-exit-code 1 -P backdrop.py >> $C/logs/u4_bg2.log 2>&1
LO=50 HI=1887 CACHE=$C/u4cache OUT=u4_50_1887.mp4 $B --factory-startup -b -Y opening/Picture-04.blend --python-exit-code 1 -P opening/film.py > $C/logs/u4_actor2.log 2>&1
echo U4DONE >> $C/logs/status2
