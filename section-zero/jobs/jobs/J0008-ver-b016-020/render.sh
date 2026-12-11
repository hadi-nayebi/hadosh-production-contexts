set -x
cd /home/hatch/workspace/section-zero/polish/pipeline/jobs/b016-020-ver
S=$(TZ=America/New_York date '+%m-%d %H:%M:%S'); echo START_AFTER $S
/home/hatch/workspace/section-zero/polish/pipeline/wt/tools/render_slot.sh nice -n 19 /home/hatch/workspace/tools/venv-capture/bin/python system/capture/capture2.py system/scenes/section-zero-b001-035.final.json - --only $(cat /home/hatch/workspace/section-zero/polish/plans/jobs/J0008-ver-b016-020/after.txt) --png-dir /home/hatch/workspace/section-zero/polish/plans/jobs/J0008-ver-b016-020/frames/after
E=$(TZ=America/New_York date '+%m-%d %H:%M:%S'); echo END_AFTER $E rc=$?
cd /home/hatch/workspace/section-zero/polish/pipeline/jobs/b016-020-ver-before
S2=$(TZ=America/New_York date '+%m-%d %H:%M:%S'); echo START_BEFORE $S2
/home/hatch/workspace/section-zero/polish/pipeline/wt/tools/render_slot.sh nice -n 19 /home/hatch/workspace/tools/venv-capture/bin/python system/capture/capture2.py system/scenes/section-zero-b001-035.final.json - --only $(cat /home/hatch/workspace/section-zero/polish/plans/jobs/J0008-ver-b016-020/before.txt) --png-dir /home/hatch/workspace/section-zero/polish/plans/jobs/J0008-ver-b016-020/frames/before
E2=$(TZ=America/New_York date '+%m-%d %H:%M:%S'); echo END_BEFORE $E2
