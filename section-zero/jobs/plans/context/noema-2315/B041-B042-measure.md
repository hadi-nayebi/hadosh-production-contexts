---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B041-B042-MEASURE
updated: "2026-12-11 23:15 EST"
---
# B041–B042 primary timing measure

Primary sources only: `~/workspace/section-zero/assets-intake/computer/review-word-timing.json`, `review-clock.json`, `Direction-section-transcript.txt`, `Direction-review.srt`.

## Exact search (absent)

- B041 target, exact: "Which two arrows still point almost the same way?" — **0 hits** in all 42 `review-word-timing.json` entries (beat ids `entry`, `45`–`76` incl. lettered variants), 0 hits in `Direction-section-transcript.txt`, 0 hits in `Direction-review.srt`. No beat id, line, start, or word start/end exists to quote for this line in the primary sources.
- B042 target, exact: "Look at the houseboat and the cutter." — **0 hits** in all 42 `review-word-timing.json` entries (same beat-id set), 0 hits in `Direction-section-transcript.txt`, 0 hits in `Direction-review.srt`. No beat id, line, start, or word start/end exists to quote for this line in the primary sources.
- `review-clock.json` contains only 41 `[beat, duration]` pairs for beats `45`–`76` (incl. lettered variants); it has no B041/B042 entries and no word onsets, so it cannot supply either line's timing.

## Anchor arithmetic (decision anchors only; no film clock invented)

- B041 cut window 267.66–270.24: duration **2.580 s**.
- B042 "Look" onset candidates 271.54 vs 271.833: delta **0.293 s**.
- Onset delta from B041 cut end (270.24): 271.54 is **+1.300 s**; 271.833 is **+1.593 s**. From B041 cut start (267.66): **+3.880 s** vs **+4.173 s**.
- No primary speech duration or onset exists for either target line, so no primary duration/onset delta can be computed.

## Load-bearing claims (3)

1. Neither target line is present in any of the four primary sources (`review-word-timing.json` beats `entry`, `45`–`76`; transcript and SRT exact-string search 0/0), so primary timing **cannot decide** the B042 anchor 271.54 vs 271.833 and cannot validate the B041 cut 267.66–270.24.
2. The only decidable quantities are anchor-internal: B041 window 2.580 s and candidate separation 0.293 s; choosing an anchor requires a measured film/waveform onset outside these primary files — do not average the candidates.
3. `review-clock.json` (beats `45`–`76` durations only) provides no B041/B042 onset evidence and must not be used as a film clock for these beats.

## Objectively-incorrect check

None found in `stage-2310/B041-B042-decisions.md` vs primary: that file frames the anchor, durations, and line identity as measurements/questions to resolve, and asserts nothing about these lines existing in the primary timing files that the primary files contradict.

Counts: exact hits B041 0, B042 0; word timings quoted 0; claims 3; plan_ready no; verified 0; gaps_closed 0; duplicates 0.
