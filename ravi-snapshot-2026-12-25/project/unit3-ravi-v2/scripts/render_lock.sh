#!/bin/bash
# Usage: render_lock.sh <worker> <command...>   One Blender render at a time. Max wait 15 min, then proceed and log it.
L=~/workspace/projects/section-zero-blender/unit3-ravi-v2/render.lock; W=$1; shift
t0=$(date +%s.%N); n=0
until mkdir $L 2>/dev/null; do sleep 2; n=$((n+2)); [ $n -ge 900 ] && { echo "LOCK MAXWAIT $W"; break; }; done
echo $W > $L/owner; t1=$(date +%s.%N)
"$@"; rc=$?; t2=$(date +%s.%N); rm -rf $L
python3 -c "print('QUEUE_WAIT_S %.1f RENDER_S %.1f RC $rc' % ($t1-$t0, $t2-$t1))"; exit $rc
