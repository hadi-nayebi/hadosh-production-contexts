#!/bin/sh
export MESA_SHADER_CACHE_DISABLE=true
cd /home/claude/q4/wt/studio/04-style/bible/scripts
while pgrep -f hero.py > /dev/null; do sleep 5; done
R=../renders/v2
for p in skyline landmarks parallel; do python3.13 city_sheet2.py $p $R/city/$p.png --res 1920 1080 > $R/city/$p.log 2>&1; done
python3.13 char_sheet2.py window $R/chars/window.png --res 1920 1080 > $R/chars/window.log 2>&1
ACT=3 python3.13 cs_night.py $R/cs/k6.png --honey 0.55 --res 640 360 > $R/cs/k6.log 2>&1
python3.13 colour_script.py --render > $R/cs_render2.log 2>&1
echo B_DONE > $R/round2b_done.txt
python3.13 hero.py ../renders/v2/hero/hero_v2.png --bake ../renders/v2/mt/run2/bake > ../renders/v2/hero/hero_v2.log 2>&1
echo HERO3 >> ../renders/v2/round2b_done.txt
