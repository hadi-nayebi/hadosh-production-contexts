---
id: N-721
beat: B026-B030
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
claims: 3
verified: 0
wrong: 0
json_writes: 1
---

# N-721 CODE B026-B030 Ravi-only audit

Source (read-only, python/grep only, no project code run, integrated not edited):
`integrated/section-zero/b026-030.json`, `audio_runs.audio-6`. Root check:
`integrated/section-zero-b001-035.final.json` `voice_modes.default: "mixed"`.

Rule: Ravi-only = zero non-Ravi; one clip = hard FAIL.
Strict = `voices.hadi: null` AND `voices.default: "ravi"` AND `asset: ravi-*`.
Trap = hadi non-null / asset is hadi line / no default.

## Counts (exact)
- In-scope B026-B030: 5 entries, strict 0/5, trap 5/5 -> hard FAIL as-is for Ravi-only/default playback.
- Whole file: 6 entries, strict 0/6, trap 6/6 (6th = voice-031/B031 spill, out of scope, not patched).

| id | asset (default played) | voices.hadi | voices.ravi | voices.default | verdict |
|---|---|---|---|---|---|
| voice-026 | line-b026 | line-b026 | ravi-b026 | absent | TRAP |
| voice-027 | line-b027 | line-b027 | ravi-b027 | absent | TRAP |
| voice-028 | line-b028 | line-b028 | ravi-b028 | absent | TRAP |
| voice-029 | line-b029 | line-b029 | ravi-b029 | absent | TRAP |
| take-30 | take-30 | take-30 | ravi-b030 | absent | TRAP |

All 5 also `voices.previous: null`; ravi assets ravi-b026..ravi-b030 exist in `assets` with "Ravi TTS, not Hadi" notes. Presence of a ravi alternative does not make it strict: asset+hadi still point at Hadi (B030: take-30), and root default is "mixed", so fallback/default is non-Ravi.

## Patch
`patch-B026-030-strict-n721.json` (json_writes: 1): before/after for all 5 traps ->
`asset: ravi-b0xx`, `voices: {hadi: null, ravi: ravi-b0xx, previous: null, default: "ravi"}`.
Not applied to integrated; Ravi to integrate/review (no self-review).

## Claims (max 3, unverified pending Ravi)
1. B026-B030 strict 0/5, trap 5/5; Ravi-only hard FAIL until patch integrated (incl. root default or per-clip default honoured by player - player behaviour not verified here).
2. Ravi alternatives exist for all 5 (ravi-b026..ravi-b030 in assets), so strict patch needs no new voice asset.
3. voice-031 (B031) spill in same file is also a trap (file 0/6 strict); needs its own/adjacent patch, not silently counted in B026-B030.

## Report
verified: 0 (reviewer ravi, no self-review) | wrong: 0 | duplicates: 0 | gaps_closed: 0 | gaps_open: 5 traps (+1 spill) | plan_ready: no
Blocker: Ravi review + integrate patch-B026-030-strict-n721.json (and confirm player honours per-clip default / set root default ravi for Ravi-only); until then B026-B030 must not be claimed Ravi-only.
