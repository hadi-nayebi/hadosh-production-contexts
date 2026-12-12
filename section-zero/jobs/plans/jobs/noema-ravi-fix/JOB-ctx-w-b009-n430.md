---
id: N-430
row: "0009"
beat: B009
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:37 EST"
attempts: 1
report: JOB-ctx-w-b009-n430.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:35"
end: "17:37"
branch: muse/sz-jobs
plan_ready: no
---

# N-430 — B009 W observe (primary preflight, max 3, 0 duplicates)

ARC: not asserted — no ARC tag claimed from this primary read (no fake ARC).
Preflight: primary reachable and read as plain text only; no code run. No SKIP.
Sources read: `~/workspace/section-zero/assets-intake/oned/direction/one-number/production-notes.md`; existing context `~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B009.md`; prior observe `loop-1658/JOB-ctx-w-b009-n221.md` (duplicate baseline). Claims below avoid N-221's three (noun/value reveal split; station geometry 494/658/986px; PDF clock ≠ current cut) and B009.md CONCEPTS (one number per word; canoe 2 · yacht 4 · galleon 8; camera push).

## Load-bearing claims (3)

1. **Inherited set is frozen/parked, not re-animated.** Production-notes: editorial parent's "last image contains the closed dictionary and the deep rectangular stoneware tray"; "The book remains where the opening parked it and crops against the upper-left edge"; "The final rig freezes source animation and registers the photographed set to a continuous surface for the moving camera" after a review defect where "a dictionary animation reopened the parked cover and a projected photograph exposed duplicate scenery behind the table." Load-bearing: any rebuild that replays inherited dictionary/set animation reintroduces a named, already-fixed defect. Duplicate vs N-221/B009.md: no.
2. **Vessel prints need separate editable alpha masks; residuals are known.** Production-notes: "A second inspection also caught pale printing stock around the two sails. Separate, editable alpha masks trim the stock and preserve the archived art." and "The final move retains some softness behind the left brush jar and a brief stretch in the far-right woodwork from the single photographed view." Load-bearing: masks must stay separate/editable (not baked into archived art), and the softness/stretch are accepted residuals of the single photographed view, not new defects to chase by altering station geometry. Duplicate: no.
3. **Entrance ends are cue-relative, with a named regression test.** Production-notes: "The end of every short entrance is expressed relative to its own cue. A player regression test delayed canoe by 0.25 seconds and shifted the yacht station by 18 pixels." Load-bearing: retiming must move entrance end with its own cue (not absolute time), and verification should re-run that exact delay+shift perturbation in the player rather than eyeballing the unperturbed cut. Duplicate: no (N-221 covered reveal onsets/geometry, not cue-relative ends or this test).

## Honesty / blocker
claims=3, sourced_items=3, duplicates=0, verified_ok=0, verified_wrong=0, gaps_closed=0, decision_changed=0, plan_ready=no. B009.md still `plan_ready: no — missing: everything except concepts`, `sources_read: 0`; this observe pass does not close that. No player/frame check performed; current-cut exact cues not read here. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-430,B009,W,17:35,17:37,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
