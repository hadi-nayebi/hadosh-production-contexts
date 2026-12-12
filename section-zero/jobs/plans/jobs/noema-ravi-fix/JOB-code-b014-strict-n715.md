---
id: N-715
beat: B014
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 1
verified: 0
wrong: 0
---
# N-715 CODE B014 strict Ravi-only patch

Context: Ravi-only = zero non-Ravi voice; one non-Ravi clip is hard FAIL. N-703 flagged B014; strict pattern is B015 hadi:null. Inspected ONLY B014 in `integrated/section-zero/b011-015.json` (grep/python JSON read, no project code run). Integrated file NOT edited; no self-review.

Claims (3, exact values):
1. Before: `audio_runs.audio-3` clip `id:"voice-14"`, `asset:"swap-voice-14"`, `time:[66.945,74.075]`, `gain:0.8705`, `voices:{"hadi":"swap-voice-14","ravi":"ravi-b014","previous":null}` — default/fallback resolves to non-Ravi `swap-voice-14`, hard FAIL under Ravi-only.
2. Ravi asset exists in same file: `ravi-b014` src `assets/audio/voice/placeholder-ravi/B014_ravi.wav` sha256 `c4461ff11e77569556328e7d909ba2fac86ba4123552c2660c1c0b87df52cf3d`.
3. After (in `patch-B014-strict-n715.json`, matching B015 `voice-15`/`ravi-b015`/hadi:null pattern): `asset:"ravi-b014"`, `voices:{"hadi":null,"ravi":"ravi-b014","previous":null}`, time/gain unchanged.

Blocker: Ravi must apply patch to integrated/live file and verify in player (voice identity + timing/gain for ravi-b014 vs swap-voice-14); unreviewed, plan_ready:no until then.
