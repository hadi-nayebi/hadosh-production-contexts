#!/bin/sh
# round 2 renders after the moving test (run in sequence so timings and memory stay clean)
export MESA_SHADER_CACHE_DISABLE=true
cd /home/claude/q4/wt/studio/04-style/bible/scripts
while pgrep -f mt_test.py > /dev/null; do sleep 10; done
R=../renders/v2
python3.13 hero.py $R/hero/hero_v2.png --bake $R/mt/run2/bake > $R/hero/hero_v2.log 2>&1
python3.13 cloud_test2.py $R/cloud/final --views face,below,contre,top,under,seed --tag v2 --res 960 540 > $R/cloud/final.log 2>&1
python3.13 deck_test.py $R/cloud/deck --tag v2 --res 960 540 --views street,up > $R/cloud/deck_v2.log 2>&1
python3.13 deck_test.py $R/cloud/deck --tag v2 --res 960 540 --views cliff --x1 0 > $R/cloud/deck_cliff.log 2>&1
for p in skyline herblock landmarks parallel; do python3.13 city_sheet2.py $p $R/city/$p.png --res 1920 1080 > $R/city/$p.log 2>&1; done
python3.13 char_sheet2.py window $R/chars/window.png --res 1920 1080 > $R/chars/window.log 2>&1
python3.13 colour_script.py --render > $R/cs_render.log 2>&1
echo ROUND2_DONE > $R/round2_done.txt
python3.13 hero.py ../renders/v2/hero/hero_v2.png --bake ../renders/v2/mt/run2/bake > ../renders/v2/hero/hero_v2.log 2>&1
echo HERO2_DONE >> ../renders/v2/round2_done.txt
