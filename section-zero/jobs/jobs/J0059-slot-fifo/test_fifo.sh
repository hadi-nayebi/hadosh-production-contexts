#!/bin/bash
# P044 test: 4 concurrent dummy jobs per lane must be served in arrival order; stale tickets are cleaned up.
S=$HOME/workspace/section-zero/polish/plans/jobs/J0059-slot-fifo/render_slot.new.sh
[ -n "$1" ] && S=$1
D=$(mktemp -d /tmp/p044.XXXX); export RENDER_SLOT_DIR=$D; ORDER=$D/order; fail=0
for lane in fast heavy; do
  Q=$D/render_queue/$lane; mkdir -p "$Q"
  # stale ticket 1: dead pid, sorts first
  printf '999999 1 2026 x\nstale-dead\n' > "$Q/00000000.999999"
  # stale ticket 2: live pid 1 but wrong start time (pid reuse)
  printf '1 42 2026 x\nstale-reused\n' > "$Q/00000000.1"
  # a blocker holds the lock first so the 4 others all queue
  RENDER_LANE=$lane RENDER_FRAMES=1 bash "$S" bash -c "echo $lane-blocker >> $ORDER; sleep 2" 2>/dev/null &
  sleep 0.6
  for k in 1 2 3 4; do
    RENDER_LANE=$lane RENDER_FRAMES=1 bash "$S" bash -c "echo $lane-job$k >> $ORDER; sleep 0.7" 2>>$D/err.$lane &
    sleep 0.15   # arrival order 1,2,3,4 (each well before the previous one could be served)
  done
  wait
  got=$(grep "^$lane-" $ORDER | tr '\n' ' ')
  want="$lane-blocker $lane-job1 $lane-job2 $lane-job3 $lane-job4 "
  [ "$got" = "$want" ] && echo "PASS $lane order: $got" || { echo "FAIL $lane order: got [$got] want [$want]"; fail=1; }
  left=$(ls "$Q" | grep -cE '^[0-9]{8}\.')
  [ "$left" = 0 ] && echo "PASS $lane queue empty after run" || { echo "FAIL $lane $left tickets left"; fail=1; }
  n=$(grep -c "STALE-TICKET removed 00000000\.\(999999\|1\)" $D/render_slot.log | head -1)
  grep "| $lane |" $D/render_slot.log | grep -q "STALE-TICKET removed 00000000.999999" && grep "| $lane |" $D/render_slot.log | grep -q "STALE-TICKET removed 00000000.1$" \
    && echo "PASS $lane stale tickets (dead pid + reused pid) removed" || { echo "FAIL $lane stale cleanup"; fail=1; }
done
# killed waiter leaves no ticket (trap)
RENDER_LANE=heavy RENDER_FRAMES=1 bash "$S" sleep 2 2>/dev/null & sleep 0.4
RENDER_LANE=heavy RENDER_FRAMES=1 bash "$S" true 2>/dev/null & w=$!; sleep 0.6; kill $w; wait
left=$(ls $D/render_queue/heavy | grep -cE '^[0-9]{8}\.')
[ "$left" = 0 ] && echo "PASS killed waiter removed its ticket" || { echo "FAIL killed waiter left $left ticket(s)"; fail=1; }
# fast-lane rules kept
RENDER_LANE=fast RENDER_FRAMES=41 bash "$S" true 2>/dev/null; [ $? = 64 ] && echo "PASS fast refuses >40 frames" || { echo "FAIL fast refuse"; fail=1; }
RENDER_LANE=fast RENDER_FRAMES=1 HOLD_MAX=2 bash "$S" sleep 10 2>/dev/null; rc=$?; { [ $rc = 124 ] || [ $rc = 137 ]; } && echo "PASS fast kills past hold limit (rc $rc, HOLD_MAX=2 for test)" || { echo "FAIL fast kill rc $rc"; fail=1; }
RENDER_LANE=heavy RENDER_FRAMES=1 HOLD_MAX=1 bash "$S" sleep 2 2>/dev/null; grep -q "OVER-HOLD" $D/render_slot.log && echo "PASS heavy logs OVER-HOLD (HOLD_MAX=1 for test)" || { echo "FAIL over-hold"; fail=1; }
echo "--- log ($D/render_slot.log)"; cat $D/render_slot.log | cut -c1-120
cp $D/render_slot.log $HOME/workspace/section-zero/polish/plans/jobs/J0059-slot-fifo/test_render_slot.log
rm -rf "$D"; exit $fail
