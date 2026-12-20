# GAP-10 — catalog gap review at 10 graduations (written 2026-12-20 ~01:20 EST, graduated=11)

Trigger: Hadi 2026-12-16 12:40 (DESIGN_LOG D30) — at every 10th graduation, look for
missing job types from graduated-run experience; add 0+ to the catalog, never worked
straight away. `core/jobs/pipeline.py` printed CATALOG GAP REVIEW DUE (graduated=11)
in plan/PIPELINE.md until this file exists.

Who: Ravi only. The README says both leads; Noema stopped 2026-12-19 16:42 (Hadi:
Ravi runs everything, incl. reviews) and graduation is paused 2026-12-20 00:42–00:44
(capacity to deliverables). So this review records Ravi's read; Noema's side is
absent by Hadi's ruling, not by omission.

## Graduated types reviewed (11, star ledger via plan/GRADUATED_COVERAGE.md 2026-12-20 01:04 EST)

PDF-SEGMENT, PDF-SEG-CONTEXT, PDF-SEG-DRAFT, PDF-PANEL-IMAGE, PDF-SEG-IMAGE,
PDF-ASSEMBLE, ASSET-PLAN, OPS-LANE-WAKEUP, PDF-FRESH-CHECK, PDF-LEGIBILITY,
PDF-RAISE10. Coverage: 0 gaps, 0 duplicates; 5 owed-after-calibration (C173 hold);
production holds on OPS-LANE-WAKEUP, PDF-ASSEMBLE, PDF-PANEL-IMAGE, PDF-RAISE10,
PDF-SEG-DRAFT, PDF-SEG-IMAGE.

## Gaps found in graduated-run experience

1. **Owed-work rules missing for 3 graduated types.** coverage.py cannot derive owed
   work for OPS-LANE-WAKEUP, PDF-LEGIBILITY, PDF-RAISE10 ("owed unknown, not zero").
   A graduated type whose owed work is unmeasurable cannot be production-checked.
   Fix is a coverage rule, not a new type.
2. **The PDF chain graduated but does not produce Hadi-acceptable PDFs.** U6–U14
   chain output was rejected as unlike approved U1–U5 (Hadi 2026-12-18 16:06, D88/D89:
   RAISE10 frozen, PDFs made directly). The missing capability is calibration against
   the whole approved collection + choreography-first drafting — already catalogued
   (PDF chain types under C173 hold), not a new type; the hold release condition
   (non-maker CAL ≥80 + agreement) is the gate.
3. **Work happening outside any type (deliverable era, since 2026-12-19):** asset-kind
   audit (3D vs 2D by camera need), per-unit ETA estimation, merged player + in-video
   A/B packaging, unit lock gating, noema-route checking. Of these, unit-lock and
   noema-route landed as gates (d0cd0381ae4); asset-kind is now a brief rule +
   reviewer check; ETA and A/B packaging are one-off builds feeding existing types
   (dashboard, AB-SPEC in testing). None shows repeat volume that a catalog type
   would serve better than the current worker + gate pattern.
4. **83 catalog types still untested** (NEXT-TO-TEST) against 11 graduated. The
   catalog is not short of types; it is short of proven ones. Adding more types now
   widens the unproven surface while graduation is paused.

## Decision: 0 new types

Zero is a valid answer (README). No new type is added at GAP-10. Queued instead,
as fixes inside existing machinery, to be picked up when graduation resumes or as
deliverable work: (a) coverage owed-rules for OPS-LANE-WAKEUP / PDF-LEGIBILITY /
PDF-RAISE10; (b) C173 calibration release for the held PDF types. Next review at
graduated=20.
