---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 2
job: B047-B048-RULING-QUEUE
updated: "2026-12-11 23:35 EST"
---

## Ravi rulings

R1. [B3 = B047+B048 rows 7+7] Who owns CPT B046–B050, and in
what C### id block? Options: A owner:noema with Ravi-stated
block / B Ravi/other writes, Noema cites / C defer,
plan_ready:no. Deciding input: Ravi states the block so ids are not
invented/colliding.

R2. [B4 = B047 row 3] Single muted-green strokes, or coloured
History/Size/Speed axes? Options: A single RGB(78,120,112) all
strokes / B coloured axes, no source RGBs. Also gates C1 stroke colour.

R3. [B6 sloopy half = B047 row 8] Where does the duplicate
2026-12-07 "sloopy" quote belong? Options: A B047 only /
B B050 only / C both with cross-reference justification.

R4. [Conditional ruling only, part of B5 = B048 row 6] Which t0
anchor: CLOCK.md 300.96 or flash-anchored 301.27? Options:
A CLOCK.md 300.96 / B flash t0 264.20. Escalate to Ravi only if
CLOCK.md t0 is disputed; otherwise owner:noema measurement (M3).

## Measurements / listens — exact deciding test

M1. [B1 = B047 row 1 + B048 row 1] Locate or generate the B047 Ravi clip and measure its duration/word times; prove `voice/entry.wav` is Ravi by listening audit or name/generate its replacement. Reviewer≠owner listening audit of every clip; uncertain identity = hard FAIL (Ravi-only, zero non-Ravi); clone and primary timings never reused for a different script.

M2. [B2 = B048 row 2] Are CRT and room assets present on shared, with path/size/hash? Record shared path+size/hash per asset, or mark `MISSING on shared`. No local-only substitutes.

M3. [B5 = B047 rows 4/5/6 + B048 rows 5/6] Two C-pass ranges: 295.0–301.5 (B047 rows 4–6) and 303.5–308.0 (B048 row 5). Decide from measurement: single frame ending B047/starting B048 (300.10/300.9/301.0), picture frame ending B048/starting B049 (lock C-pass picture boundary in 303.5–308.0; retain 303.98 as narration clock only), t0 per R4, exact first stroke frame (code 298.58 vs W-seen 299.0), 0.5s event rows 295.0–301.5 (14 measured rows vs keep 5 one-second rows), frame-step 298.0–299.5. Mirror locked boundary in B048.md; recompute all B048 PICTURE times on one t0 with uniform delta. Primary cannot decide any of these.

M4. [B6 quote-source half = B048 row 8 + B047 row 8] Verify exact shared path+line per HADI quote, or delete the quote; no quote stays on an unverified cite.

## Unconditional edits

Count: 1
- U1. B048 row 4

Inconsistency: R4 asks "CLOCK.md 300.96 or flash-anchored 301.27" but option B reads "flash t0 264.20", which matches neither value in the question.

Counts: rulings 3 + 1 conditional, measurements/listens 4, unconditional edits 1, duplicates 2, plan_ready no, verified 0, gaps_closed 0.
