#!/bin/bash
# Cut 14 sign renders; resumable (skips frames already on disk).
set -e
P=$HOME/workspace/projects/section-zero-blender; W=$P/work/cut14; C=$P/cut14-build; B=$HOME/workspace/tools/blender-4.3.2/blender
cd $W/opening/workshop
last=$(ls $C/u1/frames | sort | tail -1 | cut -c1-4); first=$(( ${last:-1123} + 1 ))
if [ $first -le 1356 ]; then UNIT_FRAMES=$C/u1/frames FIRST=$first LAST=1356 $B -b Atelier.blend --python-exit-code 1 -P render.py >> $C/logs/u1_render.log 2>&1; fi
echo U1DONE $(date +%s) >> $C/logs/status
cd $W
miss(){ for f in $(seq $1 $2); do [ -s $C/u4cache/u4/$3$(printf %04d $f).png ] || echo -n "$f,"; done; }
v=$(miss 50 97 cam); v=${v%,}; [ -n "$v" ] && CACHE=$C/u4cache UNIT=4 VIEWS=$v $B --factory-startup -b -Y unit-01/Atelier.blend --python-exit-code 1 -P backdrop.py >> $C/logs/u4_bg.log 2>&1
v=$(miss 1788 1887 full); v=${v%,}; [ -n "$v" ] && CACHE=$C/u4cache UNIT=4 VIEWS=$v $B --factory-startup -b -Y unit-01/Atelier.blend --python-exit-code 1 -P backdrop.py >> $C/logs/u4_bg.log 2>&1
echo U4BG $(date +%s) >> $C/logs/status
rm -f $C/u4cache/u4/u4_50_1887.mp4
LO=50 HI=1887 CACHE=$C/u4cache OUT=u4_50_1887.mp4 $B --factory-startup -b -Y opening/Picture-04.blend --python-exit-code 1 -P opening/film.py >> $C/logs/u4_actor.log 2>&1
echo U4DONE $(date +%s) >> $C/logs/status
