#!/bin/bash
# Unit 7 v1 film panels P1 (435.6 s), P2 (438.9 s), P6 (448.4 s) from the nocap scratch tree (make_nocap_tree.sh). Serial via render_slot.
FR=13068,13167,13452
G=~/workspace/section-zero/polish/plans/context/units/unit-07/groundtruth/v1
mkdir -p $G/nocap
cd /tmp/u07/nocap/system
RENDER_SLOTS=1 bash ~/workspace/section-zero/polish/tools/render_slot.sh nice -n 10 ~/workspace/tools/venv-capture/bin/python capture/capture2.py scenes/section-zero-b001-035.final.json - --only $FR --png-dir $G/nocap --no-audio 2>&1 | grep -v dbus | tail -30
echo NOCAPDONE $(date +%T)
