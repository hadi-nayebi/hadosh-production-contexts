---
id: N-716
beat: B010
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 1
---

# N-716 CODE B010 — propagate ravi-b010 voice fix to sz-jobs (N-703 rank 2)

Context: Ravi-only = zero non-Ravi voice; one non-Ravi clip is a hard FAIL.
Scope: voice-10 only. B010 draft-purpose/layer/55ms-lead items (N-449) excluded.
Method: read-only grep/python inspection of `integrated/section-zero/b006-010.json`; no project code run; integrated file not edited; no self-review.

## Claims (3 max, 0 duplicates)
1. Integrated copy already correct on Ravi: `audio_runs.audio-2` voice-10 (L5405-5421) = `asset: voice-10-revised`, `time: [46.0567, 50.8117]`, `voices: {hadi: voice-10-revised, ravi: ravi-b010, previous: null}`; asset `ravi-b010` defined L5348-5352 (`assets/audio/voice/placeholder-ravi/B010_ravi.wav`, sha256 `f6562f96…78c6370`). So no patch to integrated — propagation target is the sz-jobs copy.
2. Patch written: `patch-B010-voice-n716.json` (the 1 json write) gives before/after for sz-jobs voice-10 — before `voices:{hadi:voice-10-revised, ravi:null, previous:null}` (per N-449 L5385-5402 / N-703 rank 2; destination not re-read this run) → after `voices:{hadi:null, ravi:ravi-b010, previous:null}`, plus ensure-present `assets.ravi-b010` entry copied exactly from integrated.
3. Two flags for Ravi, not silently resolved: (a) `hadi:null` is stricter than integrated/live (which keeps `hadi:voice-10-revised`) — confirm Hadi-mode impact or restore dual-mode value on apply; the `ravi:ravi-b010` sync stands either way. (b) Default `asset: voice-10-revised` unchanged (as integrated) — Ravi-only safety depends on selector using `voices.ravi` with no fallback to asset/hadi; verify selector + player clip identity, else patch insufficient.

## Stats
verified: 0 (pending Ravi review) · wrong: 0 · duplicates: 0 · gaps_closed: 0 · plan_ready: no · json_writes: 1 (patch file only)
Blocker: Ravi applies/verifies patch on sz-jobs (and live head), rules on hadi:null vs dual-mode, and player-audits B010 clip is Ravi-only.
