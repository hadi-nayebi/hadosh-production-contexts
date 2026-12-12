# UNIT_CONCEPT — what a unit is (Section Zero)
Source: Hadi 2026-12-12 03:54 (units = variable-size beat collections, one movement, split at camera moves / talking-point turns), 13:46 (alternate unit PDFs → alternate JSON units via A/B circles), 18:26 (Unit 1 approved 100% = standard; "defining the unit concept where we have a talking point and we can assign variation and alternative cases").

## A unit is
1. **One talking point** — the single idea the viewer must leave the unit holding (Unit 1: the question + the task: "find the next move").
2. **Its beats** — a variable count, from the first beat after the previous unit's hinge sentence to its own last beat; usually bounded by a camera move.
3. **Its purpose in the video** — why it is there (Unit 1: YouTube opening — hook, retention, pose the question).
4. **One approved reference PDF** — comic-collage storyboard + timed description; once Hadi approves it, every beat file, context row and JSON value of the unit must match it. Lives in the repo: `plans/context/units/unit-NN/unit-NN-APPROVED-vK.pdf`.
5. **Variants / alternatives** — zero or more reasoned alternate versions of the same talking point (different hook, order, camera, wording), each with REASON.md, its own alternate PDF, and a unit-level JSON variant: fork at the unit's first beat, rejoin at the unit's end. Default = approved version; alternatives never block it; Hadi reviews them later in bulk through the A/B circles.

## Fields (unit-NN.json)
`unit_id, title, talking_point, purpose, beats[], boundary{starts, ends, hinge_next, status: proposed|agreed}, approved, approved_at, approved_by, approved_pdf{path, sha256}, variants[]{id, lens, reason, pdf, variants_json, status}`.

## Lifecycle
boundary proposed → Hadi agrees → UPDF-MATCH (FRAMES…ITER) → 99% → Hadi last 1% = approved → APPLY/VERIFY (≤1 slot to start) + UALT alternatives (T4) → unit-level A/B in the player.

## Status 2026-12-12 18:36
- unit-01 B001–B008 APPROVED (v9, sha 3900601ba7b6…).
- unit-02 B009–B020 boundary PROPOSED, Hadi discussing; rows 6997–7002 + 8424 pending.
- units 03–21: boundaries wait for Hadi one by one; rows 8474…8654 waiting-boundary.
