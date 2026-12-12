---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B047-B048-DECISIONS
updated: "2026-12-11 23:10 EST"
---
Apply-ready edits skipped: 3 (B047 row 2; B048 rows 3, 4); rulings: 3 unique (4 row instances); measurements: 9.

| Beat | Row | Question (≤20 words) | Options | Recommendation | Unblocks |
|---|---|---|---|---|---|
| B047 | 1 | Where is Ravi clip, and its measured duration and word times? | Locate existing Ravi clip / generate Ravi clip; clone timings never reused | Locate or generate, measure `go?`/`perpendicular`, reviewer≠owner audits identity | Ravi-only audit; removing clone from timeline |
| B048 | 1 | Is `voice/entry.wav` Ravi, or where is replacement Ravi clip? | Prove entry.wav is Ravi by listening audit / name or generate Ravi clip | Audit first; uncertain identity = hard FAIL, never assume from filename | Ravi-only audit; B048 audio placement |
| B048 | 2 | Are CRT and room assets present on shared, with path/size/hash? | Record shared path+size/hash per asset / mark `MISSING on shared` | Measure each asset; no local-only substitutes | B048 buildability; asset table |
| B047+B048 | 7+7 | Who owns CPT B046–B050, and in what C### id block? | A assign owner:noema with Ravi-stated block / B Ravi/other writes, Noema cites / C defer, plan_ready:no | A, Ravi states block so ids are not invented/colliding | TEACHES/CPT ids for both beats; plan_ready path |
| B047 | 3 | Single muted-green strokes, or coloured History/Size/Speed axes? | A single RGB(78,120,112) all strokes / B coloured axes, no source RGBs | A — only option with exact source values | B047 stroke build; OPEN-1 closure |
| B047 | 6 | Which single measured frame ends B047 and starts B048? | Candidates 300.10 / 300.9 / 301.0, none preferred pre-measurement | C pass locks one value; mirror in B048.md | Beat boundary; entry_start |
| B048 | 5 | Which single measured picture frame ends B048, starts B049? | Picture boundary from C pass 303.5–308.0 / narration end 303.98 (narration clock only) | Lock picture boundary, retain 303.98 as narration clock only | B048/B049 boundary; 0.5s event table |
| B048 | 6 | Which t0 anchor: CLOCK.md 300.96 or flash-anchored 301.27? | A CLOCK.md 300.96 / B flash t0 264.20; escalate only if CLOCK.md disputed | A — measured clock other beats cite; recompute all times, uniform delta | OPEN-2 closure; all B048 PICTURE times |
| B047 | 4 | Exact first stroke frame: code 298.58 or W-seen 299.0? | C pass 295.0–301.5 at 0.5s + frame-step 298.0–299.5 | Measure exact frame; do not average the two values | OPEN-2 closure; stroke timing |
| B047 | 5 | What are 0.5s event rows 295.0–301.5 from C pass? | 14 measured rows (time/word/strokes/marks/bracket/camera) / keep 5 one-second rows | Write 14 rows from row-4 C pass | Event table; plan_ready checklist |
| B048 | 8 | What primary shared source supports each HADI quote? | Cite exact shared path+line per quote / delete quote | Verify each; no quote stays on unverified cite | Quote validity; doc_comments.py gap |
| B047 | 8 | Where does duplicate 2026-12-07 "sloopy" quote belong? | A B047 only / B B050 only / C both with cross-reference justification | A or B per source context; not both silently | Dedup B047/B050; misplaced-quote check |
