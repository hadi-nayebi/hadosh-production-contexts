#!/bin/bash
# Unit 5 v1 panel frames: (a) groundtruth = staging measurement copy work/u04-staging (with placeholder captions, what the video shows)
# (b) nocap = same copy with skel-cap-b048..b056 nodes removed (work/u05-pdf/nocap; scratch only, never staged) = the picture under the
# placeholder caption, used as the restyle input so the comic never invents what the caption hides.
FR=9427,9470,9593,9670,9687,9741,9882,9963,10074,10116,10149,10170,10194,10224,10414,10470,10488,10528,10618,10685,10808,10869,10875,10884,10929,11078
cd ~/workspace/section-zero/polish/work/u04-staging/system
RENDER_SLOTS=1 bash ~/workspace/section-zero/polish/tools/render_slot.sh nice -n 10 ~/workspace/tools/venv-capture/bin/python capture/capture2.py scenes/section-zero-b001-035.final.json - --only $FR --png-dir ~/workspace/section-zero/polish/plans/context/units/unit-05/groundtruth/v1/raw --no-audio 2>&1 | tail -2
echo gt done $(date +%T)
cd ~/workspace/section-zero/polish/work/u05-pdf/nocap/system
RENDER_SLOTS=1 bash ~/workspace/section-zero/polish/tools/render_slot.sh nice -n 10 ~/workspace/tools/venv-capture/bin/python capture/capture2.py scenes/section-zero-b001-035.final.json - --only $FR --png-dir ~/workspace/section-zero/polish/plans/context/units/unit-05/groundtruth/v1/nocap --no-audio 2>&1 | tail -2
echo ALLDONE $(date +%T)
