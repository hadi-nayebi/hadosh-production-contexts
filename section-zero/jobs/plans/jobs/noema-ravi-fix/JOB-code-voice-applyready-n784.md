---
id: N-784
beat: B001-B035
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-784 CODE B001-B035 voice-gaps apply-readiness — NOT apply-ready (gates, not data)

Python check of `patch-voice-gaps-n765.json` vs `integrated/section-zero/*.json`
(read-only, after N-774 PASS-as-proposal). No self-review; Ravi reviews.

## Claim 1 — before-values: none missing, none stale

40 entries, 5 `set_clip_end` trims, 35 `none`. Every trim carries
`clip/from/to/trim_s/gate`; every entry carries `prev/prev_time/next/next_time`.
All 5 target clip ids resolve exactly once in integrated (voice-006 in
b001-005.json `audio_runs/audio-1[5]`; voice-b032-01..04 in b031-035.json
`audio_runs/audio-7[0..3]`), each `from` equals current clip end exactly
(23.85, 201.625, 203.915, 206.75, 209.43), and all 80 prev/next times match
integrated (missing=[], mismatches=[]). Mechanically, the JSON edit needs
nothing else.

## Claim 2 — assets: patch references none; two pre-existing gaps

Patch has zero `asset/file/path/target/before/expected` fields. Trimmed
clips' `voices.ravi` (ravi-b006, ravi-b032-01..04) are all defined in their
file's `assets` registry with `src`+`sha256`. BUT: (a) default `asset`
line-b006 / line-b032-01..04 has NO registry entry (5/5 missing) — trim
doesn't touch it, yet any non-Ravi-mode/fallback playback of these clips is
unresolved, and Ravi-only still depends on mode selecting `voices.ravi`
(N-774 claim 2); (b) the 5 Ravi `src` wavs
(`assets/audio/voice/placeholder-ravi/B006_ravi.wav`, `B032-0{1..4}_ravi.wav`)
do not exist under `ravi-fix/` or `ravi-fix/integrated/` — the listen gate
cannot be discharged from this tree.

## Claim 3 — exact blockers to apply

1. `apply:false` + per-trim `gate`: Ravi/player listen at 23.2–23.9s and
   198.6–210.8s must confirm speech tails end before next starts; if audible,
   do not trim. Not discharged (and see 2b: wavs absent locally).
2. No target file/path in patch — applier must infer b001-005/b031-035 by
   clip-id lookup (unique today, so resolvable, but not self-contained;
   a stale/renamed tree would silently mis-target).
3. Default-asset registry gap (2a) if apply is bundled with any
   voice-mode/fallback claim — hard FAIL risk in Ravi-only, not fixed here.
No other blockers: no missing/stale before-values, no missing Ravi asset
definitions, no duplicate target ids. Verdict: data-ready, gate-blocked;
plan_ready stays no until Ravi listen + review.
