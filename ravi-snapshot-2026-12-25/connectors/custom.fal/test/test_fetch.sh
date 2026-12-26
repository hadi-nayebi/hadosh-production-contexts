#!/bin/bash
# Offline selftest for `fal_submit.py fetch` (mock fixtures; no network, no fal calls).
set -u; T=$(mktemp -d); cd "$T"; S=~/workspace/custom-connectors/custom.fal/bin/fal_submit.py
ffmpeg -v error -f lavfi -i "sine=f=220:d=2.5" -ar 24000 -ac 1 a1.wav
ffmpeg -v error -f lavfi -i "sine=f=330:d=3" -ar 24000 -ac 1 a2.wav
T="$T" python3 - <<'E'
import json,os
T=os.environ["T"];Q="https://queue.fal.run/fal-ai/chatterbox/requests"
log=[{"request":"U07-R01","seed":i,"text":"t","request_id":f"r{i}","status_url":f"{Q}/r{i}/status","response_url":f"{Q}/r{i}"} for i in (1,2,3)]
open("sub.jsonl","w").write("".join(json.dumps(r)+"\n" for r in log))
m={Q+"/r1/status":{"seq":[{"json":{"status":"IN_QUEUE"}},{"json":{"status":"IN_PROGRESS"}},{"json":{"status":"COMPLETED"}}]},
   Q+"/r1":{"json":{"audio":{"url":"https://v3.fal.media/f/a1.wav"}}},
   Q+"/r2/status":{"json":{"status":"COMPLETED"}},Q+"/r2":{"json":{"audio":{"url":"https://v3.fal.media/f/a2.wav"}}},
   Q+"/r3/status":{"json":{"status":"IN_PROGRESS"}},
   "https://v3.fal.media/f/a1.wav":{"file":T+"/a1.wav"},"https://v3.fal.media/f/a2.wav":{"file":T+"/a2.wav"}}
json.dump(m,open("mock.json","w"))
E
ok=1
out=$(python3 $S fetch sub.jsonl --mock mock.json --takes-dir takes --every 0.2 --max-wait 1 2>&1)
grep -q "take 1: take-1.wav 2.5 s 24000 Hz" <<<"$out" || ok=0
grep -q "take 3: TIMEOUT" <<<"$out" || ok=0
cmp -s takes/U07-R01/take-1.wav a1.wav || ok=0
out2=$(python3 $S fetch sub.jsonl --mock mock.json --takes-dir takes --every 0.2 --max-wait 1 2>&1)
grep -q "take 1: exists" <<<"$out2" || ok=0
echo '{"request":"U07-R01","status_url":"https://queue.fal.run/fal-ai/chatterbox/text-to-speech","response_url":"x"}' > bad.jsonl
python3 $S fetch bad.jsonl --mock mock.json --takes-dir t2 2>&1 | grep -q "never calls a submit endpoint" || ok=0
rm -rf "$T"; [ $ok = 1 ] && echo "FETCH SELFTEST PASS" || { echo "FETCH SELFTEST FAIL"; exit 1; }
