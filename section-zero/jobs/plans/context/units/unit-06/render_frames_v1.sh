#!/bin/bash
# Unit 6 v1 panel frames: (a) groundtruth = staging measurement copy work/u04-staging (fragments b056-060/b061-065 blob-exact to
# muse/sz-next fc85c6d per hidden_files/stage/state.json; root differs only by Unit 1 clock/cue rows, picture of Unit 6 unchanged);
# (b) nocap = work/u06-pdf/nocap (hardlinked copy, only skel-cap-b057..b065 nodes removed; scratch only, never staged).
# render_slot default slots (2 when MemAvailable >1.5 GB; 3.1 GB at 00:15 EST) - the serial queue is kept, a second heavy slot was free.
FR=$(python3 -c "print(','.join(str(round(t*30)) for t in [371.4,375.1,377.4,379.1,382.0,385.4,388.8,390.8,392.0,395.3,397.4,399.6,402.9,408.2,410.3,414.6,418.0,421.4,425.2,429.9,432.5]))")
cd ~/workspace/section-zero/polish/work/u04-staging/system
bash ~/workspace/section-zero/polish/tools/render_slot.sh nice -n 10 ~/workspace/tools/venv-capture/bin/python capture/capture2.py scenes/section-zero-b001-035.final.json - --only $FR --png-dir ~/workspace/section-zero/polish/plans/context/units/unit-06/groundtruth/v1/raw --no-audio 2>&1 | tail -2
echo gt done $(date +%T)
cd ~/workspace/section-zero/polish/work/u06-pdf/nocap/system
bash ~/workspace/section-zero/polish/tools/render_slot.sh nice -n 10 ~/workspace/tools/venv-capture/bin/python capture/capture2.py scenes/section-zero-b001-035.final.json - --only $FR --png-dir ~/workspace/section-zero/polish/plans/context/units/unit-06/groundtruth/v1/nocap --no-audio 2>&1 | tail -2
echo ALLDONE $(date +%T)
