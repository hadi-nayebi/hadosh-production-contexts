#!/bin/bash
cd "$(dirname "$0")"
export MESA_SHADER_CACHE_DISABLE=true
L=../renders/sheets_log.txt; rm -f $L
mkdir -p ../renders/chars ../renders/city ../renders/keys
for p in window lineup turn faces faces2; do echo "== char $p" >> $L; python3.13 char_sheet.py $p ../renders/chars/$p.png --res 1920 1080 2>&1 | grep -E "STATS|Traceback|Error:|line [0-9]" >> $L; done
echo "== char poses" >> $L; python3.13 char_sheet.py poses ../renders/chars/poses.png --res 2400 900 --transparent 2>&1 | grep -E "STATS|Traceback|Error:|line [0-9]" >> $L
for p in districts landmarks herblock office power streams; do echo "== city $p" >> $L; python3.13 city_sheet.py $p ../renders/city/$p.png --res 1280 720 2>&1 | grep -E "STATS|Traceback|Error:|line [0-9]" >> $L; done
for k in c1 c2 c3 r1 r2 p1 u1 u2 w1 o1 o2 s1 f1 f2 e1; do echo "== key $k" >> $L; python3.13 ckey.py $k ../renders/keys/$k.png 2>&1 | grep -E "RENDER|Traceback|Error:|line [0-9]" >> $L; done
python3.13 cloud_sheet.py seed ../renders/cloud/seed.png 2>&1 | grep -E "Traceback|Error" >> $L
echo DONE >> $L
