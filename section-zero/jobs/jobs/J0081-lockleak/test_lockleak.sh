#!/bin/bash
# J0081 test: old vs new render_slot.sh with a daemon started inside the hold; review.py serve refusal. Test dir only.
cd ~/workspace/section-zero/polish
T=/tmp/locktest; rm -rf $T; mkdir -p $T
OLD=plans/jobs/J0081-lockleak/render_slot.sh.before; NEW=tools/render_slot.sh
PY=~/workspace/tools/venv-capture/bin/python
for V in OLD NEW; do S=${!V}
  d=$(RENDER_SLOT_DIR=$T bash $S bash -c 'setsid nohup sleep 97 >/dev/null 2>&1 </dev/null & echo $!' 2>/dev/null)
  sleep 0.5; echo "[$V] daemon pid $d; holders of render.lock after the job exited: $(lsof -t $T/render.lock 2>/dev/null | tr '\n' ' ')"
  st=$(date +%s%N); RENDER_SLOT_DIR=$T timeout 6 bash $S true 2>/dev/null; rc=$?
  echo "[$V] next heavy job rc=$rc (124 = blocked by leaked lock) after $(( ($(date +%s%N)-st)/1000000 )) ms"
  kill $d 2>/dev/null; sleep 0.3; rm -rf $T/render_queue
done
for V in OLD NEW; do S=${!V}
  RENDER_SLOT_DIR=$T bash $S $PY -c "
import os
fds=[os.readlink('/proc/self/fd/'+f) for f in os.listdir('/proc/self/fd') if os.path.exists('/proc/self/fd/'+f)]
print('[$V] render lock fds inherited by the command:', [x for x in fds if 'render' in x])" 2>/dev/null
done
echo "[OLD path] review.py serve started inside the OLD render_slot (inherits fd 9):"
( cd pipeline/wt; MUSE_REVIEW_PORTFILE=$T/pf.json RENDER_SLOT_DIR=$T timeout 60 bash ../../$OLD $PY system/capture/review.py serve 2>&1 | tail -1; echo "rc=${PIPESTATUS[0]}" )
echo "portfile written: $([ -f $T/pf.json ] && echo yes || echo no); holders of render.lock now: $(lsof -t $T/render.lock 2>/dev/null | wc -l)"
echo "[NEW path] _drop_render_locks() as seen by a command under the NEW render_slot:"
( cd pipeline/wt/system/capture; RENDER_SLOT_DIR=$T bash ~/workspace/section-zero/polish/$NEW $PY -c "
import review; print('locks found:', review._drop_render_locks())" 2>&1 | tail -1 )
st=$(date +%s%N); RENDER_SLOT_DIR=$T timeout 6 bash $NEW true; echo "final heavy job rc=$? after $(( ($(date +%s%N)-st)/1000000 )) ms"
