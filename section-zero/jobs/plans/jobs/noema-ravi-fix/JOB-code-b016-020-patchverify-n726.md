---
id: N-726
beat: B016-B020
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
---

# N-726 CODE B016-B020 patch-verify (in-memory simulation only)

Sources (python-read only; nothing written/applied):
`integrated/section-zero/b016-020.json` (`audio_runs.audio-4[0..4]`, voice-16..voice-20)
+ `patch-B016-020-strict-n719.json` (5 clips).
Strict rule: `voices.ravi` non-null AND `voices.hadi=null` AND
`voices.previous=null` AND `default="ravi"` AND `asset=voices.ravi`.
Ravi-only = zero non-Ravi; one non-Ravi clip = hard FAIL.

## Counts (exact, simulated)
- Before: n=5, strict=0/5, ravi_present=5/5, hadi_non_null=5/5,
  previous_non_null=0/5, default_key=0/5, default_ravi=0/5,
  asset_ravi=0/5, asset_hadi=5/5 → hard FAIL (trap 5/5).
- Patch `before` matches source exactly: 5/5, mismatches=0.
- After (in-memory apply of patch `after`): n=5, strict=5/5,
  ravi_present=5/5, hadi_non_null=0/5, previous_non_null=0/5,
  default_key=5/5, default_ravi=5/5, asset_ravi=5/5, asset_hadi=0/5.
- Ravi assets present in `assets` table: ravi-b016..ravi-b020 = 5/5
  (assets table holds only these 5). All `voices` paths in file = the
  same 5 entries; no other voice entries to leak non-Ravi.

## Claims (max 3)
1. Patch is faithful: its 5 `before` blocks equal current source
   (asset/default/voices) with 0 mismatches, so it applies cleanly.
2. Simulated apply flips strict 0/5 → 5/5 with zero non-Ravi reachable
   via hadi/previous/default/asset on voice-16..voice-20.
3. Simulation is not integration: source on disk remains 0/5 strict
   hard FAIL until Ravi/integrator applies the patch and player-checks.

## Metrics
verified: 0 (unreviewed, reviewer ravi; no self-review) · wrong: 0 ·
duplicates: 0 · gaps_closed: 0 · plan_ready: no

## Blocker
Ravi/integrator must apply `patch-B016-020-strict-n719.json` to the
live/integrated fragment and confirm in player [ravi] only, no fallback;
until then B016-B020 on disk is 5/5 trap / hard FAIL in Ravi-only mode.
