---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B045-B046-MEASURE
updated: "2026-12-11 23:15 EST"
---
# B045-B046 measure — primary computer package only

Primary read: `assets-intake/computer/review-word-timing.json`, `review-clock.json`, `Direction-section-transcript.txt`, `Direction-review.srt`; `pins.json`/`projected-pair.json` checked, no timing/words (coordinates only), not relevant. Local queue = NOT DONE until shared; reviewer Ravi, no self-review.

## Claim 1 — no single primary B045 or B046 line contains the requested word set
The words split across computer beats 45/46/49, and `move`, `lift` (exact), and `end` occur 0 times in word-timing, transcript, and SRT (`lifted` occurs once). Therefore computer beat numbers 45/46 are not, by themselves, the film B045/B046 lines sought.

- beat `45`, start `7.14`, line: "Remember this photograph? We gave each boat two numbers, one for size and one for history. Together, they gave its arrow a direction."
  - `this` 7.61-7.81; `size` 11.22-11.77; `history.` 12.33-12.86. No `move`/`lift`/`speed`/`end`.
- beat `46`, start `16.84`, line: "Then we gave speed its own axis. That third number lifted some arrows above the plane and sent others below it."
  - `speed` 17.47-17.76; `number` 19.37-19.97; `lifted` 19.97-20.28. No `fourth`.
- beat `49`, start `38.30667`, line: "Imagine a fourth axis perpendicular to all three. The distant origin lets us picture it. The boat map sits at its tip."
  - `fourth` 38.897-39.217. No `number`.
- `review-clock.json` durations corroborate starts only: `45`=9.7 (7.14+9.7=16.84), `46`=7.266666666666667, `49`=8.566666666666667.

## Claim 2 — primary `fourth` onset decides neither candidate
Relative to its beat start: 38.897 - 38.30667 = **0.59033s onset**, 39.217 - 38.30667 = **0.91033s offset** (0.46s after first word `Imagine` 38.437). This is ~1.88s before both decision candidates `2.47-2.75` and `2.48-2.91`, so it matches neither and cannot choose between them; it is a different take/numbering context from the Ravi/clone clip those candidates describe. Do not adopt 0.59-0.91 as B046 timing.

## Claim 3 — transcript/SRT add no finer `fourth` onset
Transcript at `0:38`: "Imagine a fourth axis perpendicular to all three. The distant origin lets us picture it. The boat map sits at its tip." SRT cue 11 `00:00:38,437 --> 00:00:41,327`: "Imagine a fourth axis / perpendicular to all three." Cue-level only; word onset remains the JSON value above.

## Objectively-incorrect thing vs stage-2310/B045-B046-decisions.md
None found. That file already requires obtaining/measuring the named Ravi clip for B045 (move/this/size/history/lift/speed/end) and B046 (fourth/number), says clone times are not final/cut_t0, and says neither fourth candidate is adopted by default — consistent with this primary check. The only error to avoid is equating computer beats 45/46 with film B045/B046, which the decisions file does not do.

Counts: claims 3, primary beats quoted 3, requested words found this/size/history/speed/lifted/fourth/number, absent move/lift/end, plan_ready no, verified 0, gaps_closed 0, duplicates 0.
