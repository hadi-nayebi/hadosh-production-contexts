# Fresh check v19 — Unit 4 storyboard v7 (different fresh worker, 2026-12-14 01:23 EST)

PDF checked (exact delivered bytes, both copies identical):
`unit-04-storyboard-v7.pdf` sha256 `f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044`,
20,775,243 bytes, 29 pages. No rebuild, no edit.

## Why this check exists
v18 PASS was on sha `202c9c79…` (page 1 read "Consolidated: 85%"). The builder then
rebuilt only to print 99, producing f9f8d28d — a file no fresh check had seen, so
`pdfscore.py 4` correctly read 85, fresh "stale (other PDF)".

## Page-image diff vs the v18-checked file
`work/u4v7/checked_202c.pdf` (sha256 verified = 202c9c79…) and the delivered f9f8 file
both rendered at 100 dpi (`work/u4v7/fresh5/a|b/`):
- Pages 2–28: pixel-identical (same PNG sha256), 27/27.
- Pages 1 and 29: differ, as claimed. Nothing else changed.

So every v18 panel verdict carries over exactly: P7/P8/P9 coracle ray frame-green
(P8 median (37,112,62), P9 (36,112,62) vs frame (38,114,64), 0 stray green, teal fans
(29,72,71)); 'houseboat'/'cutter' plates whole on P8–P11, P13–P17; ≤2 balloons/panel,
none covering key objects; narration descriptions match panels.

## Page 1 (read visually from the f9f8 render)
- "Consolidated: 99%" · "all checks done · left: Hadi 1%".
- Header block below the subtitle (STAMPED / 80% GATE / PANELS lines, right column)
  is pixel-identical to the v18 file, so the measured 10 px PANELS-to-border clearance
  at 300 dpi is unchanged; no overlap, nothing crammed.
- Checklist: every item full except Hadi approval (0/1);
  15+14+10+10+5+10+15+15+5+5 = 99. Matches the printed score.
- Cosmetic only: the box heading still reads "What's left to 99" while the page is at
  99 (its items are Hadi's 1% + film work outside this PDF's score). Not a score error.

## Page 29 (read visually)
Score appendix lists every item at full weight, fresh item citing fresh_check_v18,
ends "Raw 99.0%; gate pass; total 99.0%." Consistent with page 1.

## Re-run on the delivered file
- `transcript_check_u04_v7.py`: 13 beats, drawn panels 18, mismatches 0.
- `visual_gate.py --narration unit-04-storyboard-v7.pdf 99`: pass True, score_out 99.0,
  VISUAL STORY 1146 words, WHY 1451 words, panels_described 18/18, fails [].
- Right-edge ink: 0 px in the rightmost 4 px column on all 29 pages (100 dpi renders).

OFF: none.
VERDICT: PASS — on sha f9f8d28d itself. Nothing may be rebuilt after this check;
any rebuild voids it (RAVI_MISTAKES M-01).
