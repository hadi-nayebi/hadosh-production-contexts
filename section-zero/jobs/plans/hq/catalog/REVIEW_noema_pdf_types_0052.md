# Review — Noema's 13 PDF job-type drafts (Ravi side, 2026-12-15 ~00:55 EST)
Source: plans/job_types/pdf/PDF-01..13 + README.md (draft-for-review, version 1). Read only; nothing edited or sent.
Judged against: Hadi's rulings 2026-12-14 23:51 → 2026-12-15 00:22, Ravi's merged 13 list, plans/job_types/README.md schema.

## What is good (keep)
- One file per type, identical 82-line skeleton: Purpose · How it starts · Steps · Output · Acceptance test · Timing · Communication · Final stamp · Failure. Easy to compare and to copy into instances.
- Filter front matter is rich (category, layer, stage, kind, side_chats, filter_tags, pick_when / do_not_pick_when, inputs, outputs). Sortable.
- Timing block per type with a checkpoint and a "split if over" rule; overrun = stop + record cause + split, never silent.
- Reviewer always a different worker; verdict sampled from claims with evidence.
- Commit trailers (Job-Type, Film-Delta, System-Delta, Seal-Output, Seal-Review, Schema-Version) are a stronger git stamp than our one-line proposal.
- Story rules embedded where they apply (13 arrows, labels 13 early / 5–8 later, transcript exact, conflicts stay open).

## Per file verdict
| File | Kind / target min | Verdict | Reason |
|---|---|---|---|
| PDF-01 Transcript lock check | leaf 8 | merge → PDF-02 | All 14 transcripts are locked; a lock check is a 1–2 min first step of segmentation, not a type. |
| PDF-02 Beat segmentation | leaf 15 (10–20) | fix | Over the ≤10 own-minute rule; input says "unlocked boundaries" (wrong, transcripts are locked); should output 4–8 segments + beat map + objective, absorbing PDF-01. |
| PDF-03 Reference harvest | leaf 8 | keep | = PDF-SEG-CONTEXT; make it per segment (not per beat) so count stays small. |
| PDF-04 Skeleton layout | composite 15 | fix | Over 10; it is really the segment draft (layout + balloon plan + visual narration). Make it per segment, ≤9 own, not a composite of 03/05/06. |
| PDF-05 Panel artwork | leaf 8 | fix | = PDF-PANEL-IMAGE but no "one stable prompt" (word "prompt" appears in no file) and no rule that it is a generated comic/collage image, not an asset. Target 4. |
| PDF-06 Transcript typography | leaf 8 | merge → PDF-SEG-IMAGE | Lettering per panel is the segment-image parent's own work (place panels, letter balloons, max 2 per panel). |
| PDF-07 Visual-effect annotation | leaf 8 | merge → PDF-04 | Visual narration / effect note belongs in the segment draft (VISUAL_NARRATION_STANDARD), written once per beat. |
| PDF-08 Continuity check | leaf 8 | merge → RAISE10 | Hadi 00:14: "Fold carry check into Raise10." A separate continuity type contradicts that ruling. |
| PDF-09 Collage assembly | composite 15 | fix | = PDF-ASSEMBLE; own minutes over 10 — page-1 score/changes/gaps belongs here, render detail can drop to legibility. Target 8. |
| PDF-10 Score against standard | leaf 10 | keep (rename) | = PDF-FRESH-CHECK; good: maker never scores own unit, raw vs capped split. Must bind to exact PDF SHA. |
| PDF-11 Feedback fix iteration | composite 8 | split | Mixes the +10-point review-edit (RAISE10, per segment, reads neighbours + carry) with applying one Hadi item (APPLY). Two different acceptance tests → two types. |
| PDF-12 Stamp packet to Hadi | leaf 8 | keep (+legibility) | = PDF-STAMP80; step 1 "reads at reading size" is the legibility proof; voice note + 1–2 questions should be named. Ravi-owned, ~12 min. |
| PDF-13 PDF-to-context extraction | leaf 8 | merge → FINAL100 | Extraction is one step of FINAL100 (approval record, shared-pack copy, context extraction, open asset lines). |

## Mapping: Noema 13 ↔ Ravi 13
| Ravi type | Noema source |
|---|---|
| UNIT-PDF (parent, 8) | **missing** — no unit-level composite owns transcript → Hadi 100 |
| PDF-SEGMENT (6) | PDF-01 + PDF-02 |
| PDF-SEG-CONTEXT (7) | PDF-03 |
| PDF-SEG-DRAFT (9) | PDF-04 + PDF-07 |
| PDF-PANEL-IMAGE (4) | PDF-05 |
| PDF-SEG-IMAGE (6, composite) | PDF-06 |
| PDF-ASSEMBLE (8, composite) | PDF-09 |
| PDF-LEGIBILITY (5) | PDF-12 step 1 |
| PDF-RAISE10 (9) | PDF-08 + half of PDF-11 |
| PDF-FRESH-CHECK (9) | PDF-10 |
| PDF-STAMP80 (12) | PDF-12 |
| PDF-APPLY (5) | half of PDF-11 |
| PDF-FINAL100 (8) | PDF-13 (+ approval record, shared pack, asset trigger — missing) |

Gaps both ways: her list has no unit parent, no segment unit of work, no RAISE10, no final-100; ours has no explicit lock check (folded into SEGMENT) and no distinct extraction (folded into FINAL100).

## Summed timeline (one unit, ~20 panels, 5 segments)
- Her targets, one instance each: 8+15+8+15+8+8+8+8+15+10+8+8+8 = **127 min** before multiplicity.
- With per-panel types (05/06/07 × ~20 panels, 8 each) own work ≈ 127 + 19×24 ≈ **583 worker-min**.
- Critical path (parallel panels): 01 8 → 02 15 → 03 8 → 04 15 → 05+06+07 24 → 09 15 → 08 8 → 10 10 → 12 8 ≈ **111 min to the 80 packet**, before 11 and 13.
- Target: first units **60–70 min** to full production. Ravi's 13 sums to ≈ 6+7+9+4+6+8+5+9+9+12+5+8 = 88 own on one path but runs segments in parallel: SEGMENT 6 → CONTEXT/DRAFT/IMAGE per segment in parallel ≈ 26 → ASSEMBLE 8 → LEGIBILITY 5 → RAISE10 9 → FRESH 9 → STAMP80 12 ≈ **75 min wall to 80**, still slightly over → measure first units.

## Schema checks
- No parent/composite at unit level: **fail** (composites 04/09/11 exist, but nothing owns the unit).
- `depends_on: []` and `blocks: []` empty in all 13 files: **dependency order not defined**.
- Instance creation at transcript lock (all PDF instances created at once, in dependency order): **not defined** anywhere.
- Instance front matter (instance_id, unit, segment, transcript, status, claimed_by, claimed_at, done_at): **missing**; "write claim + start time" is in prose only, no `claimed_at`/`done_at` fields → durations not measurable.
- `shared_location` in every file points at old duplicate `plans/job-instructions/pdf/`: **fix**.
- Hadi 80 stamp → 99 → 100 ladder: only the 80 packet exists; 99 polish and 100 approval absent.
- One stable image prompt / no asset creation before PDF 100: **absent**.

## Change requests (max 6)
1. **Add UNIT-PDF parent** and switch the unit of work to **segments** (4–8 per unit): context, draft, image run per segment in parallel; per-panel jobs only for image generation.
2. **Fill `depends_on`/`blocks`** in every type and add one README section: when a unit transcript locks, create all instances at once in that order (instance = copy + instance front matter incl. `claimed_at`/`done_at`).
3. **Bring every leaf to ≤10 own min**: fold PDF-01 into PDF-02, and PDF-07 into PDF-04 (made per segment); PDF-09 own work ≤8.
4. **Honour carry-in-RAISE10**: retire PDF-08 as a type; split PDF-11 into RAISE10 (+10 points per segment, reads neighbours + previous approved unit + next transcript) and APPLY (one Hadi item).
5. **Add the ladder end**: FINAL100 = approval record + shared-pack copy + PDF-13 extraction + trigger asset lines; keep legibility as a step/type before the 80 packet.
6. **PDF-05 = generated comic/collage panel from the one stable prompt** (name the prompt file, PDF_IMAGE_PROMPT row 66844), no asset creation before PDF 100; fix all `shared_location` paths to `plans/job_types/pdf/` and delete the duplicate folder once agreed.
