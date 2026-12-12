---
id: N-719
beat: B016-B020
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 1
---

# N-719 CODE B016-B020 Ravi-only audit

Source (read-only, python/grep only, no project code run, integrated/ not edited):
`integrated/section-zero/b016-020.json` — `audio_runs.audio-4[0..4]`, beats B016-B020.
Patch proposal: `patch-B016-020-strict-n719.json` (before/after per clip).
Rule: Ravi-only = zero non-Ravi; one non-Ravi clip = hard FAIL, no conditional pass.

## Counts (exact)
- voice_entries: 5 (voice-16..voice-20)
- ravi_present: 5/5 (`ravi-b016`..`ravi-b020`; assets table holds only these 5 ravi assets)
- hadi_non_null: 5/5 — size-voice, era-voice-17, voice-18-revised, recap-voice-19, closing-voice-20
- default_key_present: 0/5 (no `default` key anywhere in file)
- asset_is_hadi_default: 5/5 (de-facto default `asset` equals the hadi clip on every entry)
- strict_pass: 0/5 · trap: 5/5 → **hard FAIL** under Ravi-only strict

## Claims (max 3)
1. Ravi clips exist for all 5 beats, but presence is not strictness: every entry keeps a live hadi fallback (`voices.hadi` non-null, 5/5).
2. The fallback is also the default: `asset` points at the hadi clip 5/5 and no `default` key pins ravi, so any player path ignoring voice selection plays Hadi — trap, not Ravi-only.
3. Fix is mechanical and in the patch: per clip `voices.hadi: null`, `default: "ravi"`, `asset: ravi-b0NN`, `previous: null` unchanged; not applied here.

## Metrics
verified: 0 (unreviewed, reviewer ravi; no self-review) · wrong: 0 · duplicates: 0 ·
gaps_closed: 0 · plan_ready: no · json_writes: 1 (patch file only)

## Blocker
Ravi/integrator must apply `patch-B016-020-strict-n719.json` to the live/integrated
fragment and confirm player order is [ravi] only with no fallback; until then
B016-B020 is 5/5 trap / hard FAIL in Ravi-only mode.
