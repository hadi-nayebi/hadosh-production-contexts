#!/bin/bash
# Grid timing proofs: retime Unit 5 B then C on COPIES of the v5b scene (delivered scene untouched).
# Exit 75 = render slot busy (do other work, rerun). Never wait-loops.
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender; T=$R/origin-grid/timing; W=$T/work
B=/home/hatch/workspace/tools/blender-4.3.2/blender
SRC=$R/unit5-ravi-v2/project/Direction-05-Ravi-v5b.blend
cd $R/unit5-ravi-v2/project
run() {  # $1 in  $2 out  $3 log ; env EV A0 X0 WORD BASE KS OLD_A0 OLD_X0
  exec 9>$R/render-slot/blender.lock; flock -w 60 9 || { echo "render slot busy"; exit 75; }
  echo "$EV start $(date +%H:%M:%S)" >> $T/NOTES.md
  PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=2 timeout 1500 $B -b "$1" -t 2 --python-exit-code 1 \
     -P $T/retime_u5.py -- "$2" "$3" > "${3%.json}.log" 2>&1
  rc=$?; flock -u 9; exec 9>&-
  grep -E "CHOSEN|REPORT|SPLICE|OUTSIDE|INSIDE|KEY TIMES|RETIME|Error|NO SCALE|Traceback" "${3%.json}.log" | cut -c1-400
  echo "$EV end $(date +%H:%M:%S) rc=$rc" >> $T/NOTES.md
  return $rc
}
if [ ! -s $W/U5-timing-B.blend ]; then
  EV=B A0=1634 X0=1804 WORD=1674 BASE=1 KS=0.5,0.475,0.45,0.425,0.4,0.375,0.35,0.325,0.3 OLD_A0=1648 OLD_X0=1726 \
    run $SRC $W/U5-timing-B.blend $W/retime-B.json || exit $?
fi
if [ ! -s $W/U5-timing-BC.blend ]; then
  EV=C A0=${C_A0:-2859} X0=${C_X0:-3001} WORD=2913 BASE=4.5 KS=${C_KS:-0.85,0.825,0.8,0.775,0.75,0.725,0.7,0.65,0.6,0.55,0.5} OLD_A0=2895 OLD_X0=2990 \
    run $W/U5-timing-B.blend $W/U5-timing-BC.blend $W/retime-C.json || exit $?
fi
echo done
