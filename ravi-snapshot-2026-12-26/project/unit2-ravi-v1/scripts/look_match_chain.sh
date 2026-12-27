#!/bin/bash
# Look match (Hadi 00:46): ONE tray frame, new F783, both ways. Three Blender runs, strictly one at a time, -t 2,
# each waits for >= 1500 MB available memory.
W=~/workspace/projects/section-zero-blender/unit2-ravi-v1; P=$W/work/project; export PATH=~/workspace/tools/blender-4.3.2:$PATH
LOG=$W/logs/look_match_times.csv; mkdir -p /tmp/u2/lm; echo "step,seconds,mem_avail_mb_at_start,waited_s" > $LOG
gate(){ w0=$(date +%s); while [ "$(free -m | awk '/Mem:/{print $7}')" -lt 1500 ]; do sleep 10; done; W1=$(date +%s); M=$(free -m | awk '/Mem:/{print $7}'); WAIT=$((W1-w0)); }
run(){ gate; t0=$(date +%s.%N); "$@" > /tmp/u2/lm/$STEP.log 2>&1 || { echo "FAIL $STEP" >> $LOG; tail -5 /tmp/u2/lm/$STEP.log >> $LOG; exit 1; }; t1=$(date +%s.%N); echo "$STEP,$(python3 -c "print(round($t1-$t0,1))"),$M,$WAIT" >> $LOG; }
cd $P
STEP=plate run env CACHE=/tmp/u2/lm UNIT=2 VIEWS=59 blender --factory-startup -b -Y unit-01/Atelier.blend -t 2 -P backdrop.py
cp /tmp/u2/lm/u2/cam0059.png $W/look-match-plate.png
STEP=fast run blender --factory-startup -b -Y opening/Picture-02-Ravi-v1.blend -t 2 -P $W/scripts/fast_frame.py -- 783 $W/look-match-plate.png $W/look-match-fast.png
STEP=cycles run blender --factory-startup -b -Y opening/Picture-02-Ravi-v1.blend -t 2 -P $W/scripts/look_match.py -- render 783 $W/look-match-cycles.png
cd $W; python3 scripts/look_match.py compare look-match-fast.png look-match-cycles.png look-match look-match-plate.png
echo DONE >> $LOG
