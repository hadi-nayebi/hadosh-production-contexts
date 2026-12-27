#!/bin/bash
# Grid-timing rollout (Hadi go 11:52 EST Dec 24). R1 U5 v6, R2 U6 v5, R3 U4 v4b, in series in the render slot.
# Each step idempotent; exit 75 = slot busy (rerun later, no wait loops). New version names only.
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender; T=$R/origin-grid/timing; RO=$T/rollout; W=$T/work
B=/home/hatch/workspace/tools/blender-4.3.2/blender; LOCK=$R/render-slot/blender.lock
P5=$R/unit5-ravi-v2/project; P6=$R/unit6-ravi-v2/work/project/unit-06
note(){ echo "$1 $(TZ=America/New_York date +%H:%M:%S)" >> $T/NOTES.md; }
saveas(){ # $1 src $2 dst
  [ -s "$2" ] && return 0
  flock -w 60 $LOCK $B -b "$1" -t 2 --python-exit-code 1 -P $RO/saveas.py -- "$2" > "$RO/saveas-$(basename $2).log" 2>&1
  grep -q SAVED_AS "$RO/saveas-$(basename $2).log" || { echo "saveas failed/slot busy $2"; exit 75; }
}
for s in ${*:-r1 r2 r3}; do case $s in
r1) O=$R/unit5-ravi-v2/deliver/Unit-05-Ravi-v6.mp4; [ -s $O ] && continue
    date +%s > $RO/r1-start.txt; note "R1 U5 v6 start (est 14)"
    saveas $W/U5-timing-BC.blend $P5/Direction-05-Ravi-v6.blend
    bash $R/unit5-ravi-v2/flicker/render_v4_full.sh $P5/Direction-05-Ravi-v6.blend $O > $RO/r1.log 2>&1; rc=$?
    note "R1 U5 v6 end rc=$rc"; [ $rc = 0 ] || exit $rc ;;
r2) O=$R/unit6-ravi-v2/deliver/Unit-06-Ravi-v5.mp4; [ -s $O ] && continue
    date +%s > $RO/r2-start.txt; note "R2 U6 v5 start (est 12)"
    saveas $W/U6-timing.blend $P6/Direction-06-Ravi-v5.blend
    bash $R/unit6-ravi-v2/flicker/render_v3_full.sh $P6/Direction-06-Ravi-v5.blend $O > $RO/r2.log 2>&1; rc=$?
    note "R2 U6 v5 end rc=$rc"; [ $rc = 0 ] || exit $rc ;;
r3) O=$R/unit4-ravi-v2/deliver/Unit-04-Ravi-v4b.mp4; [ -s $O ] && continue
    date +%s > $RO/r3-start.txt; note "R3 U4 v4b start (est 10)"
    bash $R/origin-grid/prep-u4b/u4_v4b_edge.sh render splice deliver > $RO/r3.log 2>&1; rc=$?
    note "R3 U4 v4b end rc=$rc"; [ $rc = 0 ] || exit $rc ;;
esac; done
echo ALL DONE
