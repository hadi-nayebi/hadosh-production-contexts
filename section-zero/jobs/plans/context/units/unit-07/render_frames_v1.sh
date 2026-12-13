#!/bin/bash
# Unit 7 v1 frames: (a) raw = staging measurement copy work/u04-staging (fragments b066-071/b072-075a/b076-080/b081-082d blob-exact to
# muse/sz-next head fc7667ab per goal hidden_files/stage/state.json; root differs by Unit 1 clock/cue rows only, Unit 7 picture unchanged);
# (b) nocap = /tmp/u07/nocap (symlink copy, only skel-cap-* placeholder caption nodes removed from those 4 fragments; scratch, never staged).
# Times = screen seconds: B066 435.6/438.9, B067 441.2/443.6, B068 446.2/448.4, B071 451.0, B072 457.0/461.5, B076 487.0 (void).
FR=$(python3 -c "print(','.join(str(round(t*30)) for t in [435.6,438.9,441.2,443.6,446.2,448.4,451.0,457.0,461.5,487.0]))")
G=~/workspace/section-zero/polish/plans/context/units/unit-07/groundtruth/v1
cd ~/workspace/section-zero/polish/work/u04-staging/system
RENDER_SLOTS=1 bash ~/workspace/section-zero/polish/tools/render_slot.sh nice -n 10 ~/workspace/tools/venv-capture/bin/python capture/capture2.py scenes/section-zero-b001-035.final.json - --only $FR --png-dir $G/raw --no-audio 2>&1 | tail -2
echo raw done $(date +%T)
cd /tmp/u07/nocap/system
RENDER_SLOTS=1 bash ~/workspace/section-zero/polish/tools/render_slot.sh nice -n 10 ~/workspace/tools/venv-capture/bin/python capture/capture2.py scenes/section-zero-b001-035.final.json - --only $FR --png-dir $G/nocap --no-audio 2>&1 | tail -2
echo ALLDONE $(date +%T)
