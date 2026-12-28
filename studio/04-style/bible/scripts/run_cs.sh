#!/bin/sh
export MESA_SHADER_CACHE_DISABLE=true
cd /home/claude/q4/wt/studio/04-style/bible/scripts
while pgrep -f hero.py > /dev/null; do sleep 5; done
python3.13 colour_script.py --render > ../renders/v2/cs_render3.log 2>&1
echo CS_DONE > ../renders/v2/cs_done.txt
