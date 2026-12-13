#!/bin/bash
cd "$(dirname "$0")"
while ps -eo comm,args | awk '$1=="blender" && /scene_u05_v4/' | grep -q .; do sleep 10; done
sleep 20
while ps -eo comm,args | awk '$1=="blender" && /scene_u05_v4/' | grep -q .; do sleep 10; done
./run_render.sh 14,15,16,18,20,21,22,23,24,25 render_g.log
