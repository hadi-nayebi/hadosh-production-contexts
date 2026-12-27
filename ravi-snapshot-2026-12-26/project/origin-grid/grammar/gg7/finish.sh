#!/bin/bash
# J10 finish: wait for J01 AB render to queue/finish, then ONE bounded flock for expose+render, splice+review outside slot.
cd /home/hatch/workspace/projects/section-zero-blender
G=origin-grid/grammar/ab; LOCK=$PWD/render-slot/blender.lock
echo "[$(date +%H:%M:%S)] waiting for J01 AB render step (max 81 min)"
for i in $(seq 1 27); do
  if [ -f $G/end.txt ]; then echo "[$(date +%H:%M:%S)] AB done"; break; fi
  if pgrep -f 'Direction-05-AB-twoway-proo[f]' >/dev/null; then echo "[$(date +%H:%M:%S)] AB render queued/running; queueing behind it"; break; fi
  if ! pgrep -f 'run_ab2[.]sh' >/dev/null; then echo "[$(date +%H:%M:%S)] AB script gone (check run2.log); proceeding"; tail -3 $G/run2.log; break; fi
  sleep 180
done
echo "[$(date +%H:%M:%S)] flock wait (max 60 min) expose+render"
flock -E 75 -w 3600 "$LOCK" env SLOT_HELD=1 bash origin-grid/grammar/gg7/run_gg7.sh expose render
rc=$?; echo "[$(date +%H:%M:%S)] expose+render rc=$rc"; [ $rc -ne 0 ] && exit $rc
bash origin-grid/grammar/gg7/run_gg7.sh splice || exit 1
echo "[$(date +%H:%M:%S)] review"
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python3 origin-grid/grammar/gg7/review_u4c.py
echo "[$(date +%H:%M:%S)] sha256:"; sha256sum unit4-ravi-v2/deliver/Unit-04-Ravi-v4c.mp4 unit4-ravi-v2/render-v4c/B040-exposure-v4c.png
echo FINISH-OK
