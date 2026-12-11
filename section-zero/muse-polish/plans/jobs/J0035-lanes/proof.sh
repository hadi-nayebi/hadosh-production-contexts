#!/bin/bash
# P031 proof: while a heavy hold is active, (BEFORE) old single-lock script vs (AFTER) fast lane, 5-frame check.
P=$HOME/workspace/section-zero/polish; J=$P/plans/jobs/J0035-lanes; cd $P/pipeline/wt
export CHROME_BIN=/opt/hatch/bin/hatch-chromium-sandbox
PY=$HOME/workspace/tools/venv-capture/bin/python
CHK="$PY system/capture/review.py system/scenes/section-zero-b001-035.final.json --time 110 110.417 --fps 12 --no-audio"
est() { TZ=America/New_York date '+%H:%M:%S'; }
echo "== $(est) BEFORE: heavy hold 45 s, then 5-frame check via OLD single-lock script"
$P/tools/render_slot.sh sleep 45 & H=$!; sleep 2; echo "heavy owner: $(cat $P/plans/render.lock.owner)"
S=$(date +%s.%N); bash $J/render_slot.OLD.sh $CHK -o $J/before5.mp4 2>&1 | grep -E 'waited|wrote|frames'
echo "BEFORE total $(python3 -c "import time;print(round(time.time()-$S,1))") s"; wait $H
echo "== $(est) AFTER: heavy hold 45 s, then same 5-frame check via RENDER_LANE=fast"
$P/tools/render_slot.sh sleep 45 & H=$!; sleep 2; echo "heavy owner: $(cat $P/plans/render.lock.owner)"
S=$(date +%s.%N); RENDER_LANE=fast $P/tools/render_slot.sh $CHK -o $J/after5.mp4 2>&1 | grep -E 'waited|wrote|frames'
echo "AFTER total $(python3 -c "import time;print(round(time.time()-$S,1))") s; heavy still holding: $(cat $P/plans/render.lock.owner)"
wait $H
echo "== log"; tail -4 $P/plans/render_slot.log
