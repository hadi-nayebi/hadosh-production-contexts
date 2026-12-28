#!/bin/bash
cd "$(dirname "$0")"
export MESA_SHADER_CACHE_DISABLE=true
L=../renders/sheets_log2.txt; rm -f $L
for p in window turn faces faces2; do echo "== char $p" >> $L; python3.13 char_sheet.py $p ../renders/chars/$p.png --res 1920 1080 2>&1 | grep -E "STATS|Traceback|Error:|line [0-9]" >> $L; done
echo "== char poses" >> $L; python3.13 char_sheet.py poses ../renders/chars/poses.png --res 2400 900 --transparent 2>&1 | grep -E "STATS|Traceback|Error:|line [0-9]" >> $L

echo DONE >> $L
MESA_SHADER_CACHE_DISABLE=true python3.13 char_sheet.py lineup ../renders/chars/lineup.png --res 1920 760 >/dev/null 2>&1
