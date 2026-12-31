set -euo pipefail
. ./env
export PAINT_THREADS=1
mkdir -p out7 study7/parts
for start in 5881 6157 6433 6709 6985; do
  blender -b -t 1 --factory-startup --disable-autoexec study7/Study.blend --python-exit-code 1 -P r3/project.py -- --range "$start" "$((start+275))" --film "study7/parts/$start.mp4" --receipt "study7/parts/$start.json" >"study7/parts/$start.log" 2>&1 &
  pids+=($!)
  sleep .33
done
for proc in "${pids[@]}"; do wait "$proc"; done
python - <<'PY'
from pathlib import Path as P
import json
folder=P('study7/parts')
starts=range(5881,7261,276)
frames=[x for i in starts for x in json.loads((folder/f'{i}.json').read_text())]
assert [x['frame']for x in frames]==list(range(5881,7261))
assert len(set(x['rgb']for x in frames))>1370
for i in json.load(open('study7/check.json')):
 assert frames[i['frame']-5881]['rgb']==i['rgb']
(folder/'listing.txt').write_text(''.join(f"file '{i}.mp4'\n" for i in starts))
PY
ffmpeg -y -nostdin -v error -f concat -safe 0 -i study7/parts/listing.txt -an -c:v copy -video_track_timescale 15360 -movflags +faststart out7/Direction-Chapter-02-Brick-Study.mp4
python study7/verify.py
