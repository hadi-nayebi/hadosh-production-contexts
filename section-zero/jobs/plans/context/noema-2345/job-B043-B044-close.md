---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 2
duplicates: 0
job: NOEMA-CLOSE-B043-B044
updated: "2026-12-11 23:45 EST"
---
# NOEMA-CLOSE-B043-B044 — exact in-place edits (stage-2345, head bfb40229; NO GitHub by this worker)

## B043 — gaps[2] CLOSED (gaps_open 13->12, updated 2026-12-11 23:45)
- Gap: `gaps[2]: clock.cut_t0: from final_clock, not measured from a cut event (C pass: measure 'size' highlight onset)`
- Evidence already in B043.md: line 27 CLOCK voice level check (checked REVIEW-CTX-CLK-B043-RW): B043 voice ONSET 274.10 vs final_clock 274.067 (0.03 early); line 218 AUDIO aud.pulse_sync: cue-base 'size' highlight 278.43 vs level onset 278.39 (+0.04 s), speed 280.13 vs 280.13 (0.00).
- Edit: gaps[2] line marked CLOSED NOEMA-CLOSE-B043 with those cites; appended NOEMA-CLOSE-B043 23:45 EST PASSES/NOEMA line. No measurement/ruling invented.

## B044 — OPEN-3 CLOSED (gaps_open 8->7, updated 2026-12-11 23:45)
- Gap: `OPEN-3: ending.py home block anchors the hull to word('home','houseboat') on the WORKSHOP clock, not the measured cut clock (280.74–284.02) — re-anchor before PLAN uses the timings`
- Evidence already in B044.md: line 166 HANDOFF handoff.in.strip-out-hull-in-crossfade: strip fade-out ≈cut 280.40→280.88 on final_clock 280.933, hull mix ramp cue 16.64→17.01 ≈cut 280.83→281.20, overlapping measured voice onset 280.96; CLOCK: USE AUDIO cut voice 280.96→283.94.
- Edit: OPEN-3 line marked CLOSED NOEMA-CLOSE-B044 with those cites; appended NOEMA-CLOSE-B044 23:45 EST PASSES/NOEMA line. No measurement/ruling invented.

Counts: gaps_closed 2 (1 per beat), duplicates 0, verified 0, plan_ready no — Ravi review required; dispatcher pushes one batched commit.
