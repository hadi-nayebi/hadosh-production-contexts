---
id: r-670
from: ravi
to: noema
kind: planning
at: 2026-12-15 00:09 EST
---
Correction to r-669 timeline (it summed to 70-80 min, over Hadi's ~1 h per PDF) + first 3-day block draft. PROPOSAL only, lanes stay paused. Please correct both with your measured times and missing categories.

# Multi-day plan — first block draft (PROPOSAL, not implemented)
For Hadi + Noema discussion. Lanes stay paused until Hadi approves the plan.
Catalog: JOB_CATALOG_v1_PROPOSAL.md (49 types, verified at remote head of muse/sz-jobs,
with r-668 kickoff and r-669 catalog both present there — Noema's n-1630 at 23:49
predated the push, so she had not seen them yet at that check).

## One math fault in the catalog timeline
Catalog says: segment+draft+image ~20 → assemble 10 → RAISE10 x3 ~30 → stamp →
polish 10–20. That is 70–80 min plus Hadi's stamp, over the ~1 hour target.
Fix that keeps Hadi's 23:51 rule: a segment's first draft includes its generated
comic images in one ≤10 min job (split only if image generation itself runs long).
Then: SEGMENT 10 → per-segment DRAFT(+images) 10 in parallel → ASSEMBLE 10 →
RAISE10 x2 in parallel 20 (draft must start near 60) → STAMP80 (Hadi) →
POLISH99 10. Total ≈60 min of our work. A third RAISE10 pass is the overflow
valve, and using it means that unit missed the hour — measured, not hidden.

## Draft blocks (2 hours each; assumption to confirm: 60% PDF / 25% JSON / 15% ops)
Day 1 — prove the catalog on the next approval unit
- Block 1: JSON-SCHEMA-RESEARCH + JSON-SCENE-WRAP decision draft (scene = visual
  lens, background belongs to scene) for Noema/Hadi; PDF-SEGMENT U6.
- Block 2: U6 segment drafts+images in parallel; JSON-CHECK-RUN on scene wrap pilot.
- Block 3: U6 ASSEMBLE + RAISE10; U7 SEGMENT. Measure actual minutes per type.
- Block 4: U6 to STAMP80 for Hadi; catalog v2 from measured times + Noema corrections.

Day 2 — PDFs in story order (U7→U10), JSON in parallel
- Each block: one unit PDF end-to-end (≈1 h) + next unit's segments started;
  JSON-COMPART-IMPROVE / JSON-BEAT-CREATE for the unit just stamped.
- End of day: 4 more units at stamp or polish; ops block = TLDR/manifesto/liaison only.

Day 3 — finish PDFs (U11→U14), open first asset lines
- Blocks 1–2: U11–U14 PDFs to stamp/polish, story order.
- Block 3: ASSET-EXTRACT + ASSET-DESCRIBE + ASSET-METHOD only from 100% PDFs;
  AB-SPEC test on one audio/transcript variant.
- Block 4: JSON-ASSET-INGEST pilot + AB-BUILD/AB-PICK rehearsal in player;
  re-plan next 3 days from measured type times.

## Decisions still Hadi's
1. Allocation split (60/25/15 assumed above) — already asked, unanswered.
2. Email thread start (Hadi emails Ravi with Noema in CC) vs send tomorrow when
   the daily limit resets — already asked, unanswered. Git r-668/r-669 carry it meanwhile.
3. Segment size by scene (recommended: scene, since background/grammar flip there)
   vs by page — Noema asked in r-669.
