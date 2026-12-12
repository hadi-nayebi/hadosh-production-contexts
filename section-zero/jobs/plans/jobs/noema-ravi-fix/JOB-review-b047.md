---
id: N-158
row: REVIEW-B047
beat: B047
family: REVIEW
stage: review
status: done-unreviewed
owner: noema
updated: 2026-12-11 15:28 EST
attempts: 1
report: JOB-review-b047.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 8, minutes: 1}
start: 15:28
end: 15:28
branch: muse/sz-jobs
base: 5643de1b
plan_ready: no
---
# REVIEW Ravi B047.md (sz-jobs, sha c61fdf5) — N-158

Verdict: **FAIL plan-ready (Ravi's own `plan_ready: no` is correct). Effective as context, not as PLAN.**
Narration exact vs final_script B047 (316.79, dur 6.5, same). Not-built/live-ends-B039 correct.

## Wrong / misapplied (3)
1. HADI quotes misapplied: "sloopy camera" = perpendicular *speed-axis reveal* (B036), "camera perfect" = computer entry (B048). B047 has **no camera move** (file itself says so) — both PROPOSED hadi.direction items change no B047 PLAN decision. Generic duplicates.
2. Duplicate `## PROPOSED` sections (W-pass + H-pass) — parser/consumer ambiguity.
3. EVENTS claim 0.5s table but rows are 295.5/297.5/299/300/301 — not a 0.5 grid; sources admit reuse, no frames opened.

## Missing for PLAN
- Placed clock: beat 301.281–307.379, voice 301.381–306.582 (P071) absent; only cut/final_clock — PLAN would build on wrong clock.
- Static hold 295.5–298.5 = 3.0s+ still, violates no-still->3s; no motion/pulse spec (perpendicular/three pulses in plan ≈301.16/301.99 absent).
- Colour conflict unresolved: cut single muted-green strokes vs plan cream axes ≥3:1 + coloured plaques; right-angle marks 2 axes (code) vs 3 marks xy/yz/zx (plan) — no decision.
- No label cap/contrast/phone check for bracket (49px/NotoSans30 at cut res ≠ 720p cap≥34 proof).
- No neighbour continuity: houseboat-b044 stays, ray dim 60%/35%, one-speed-axis rule absent.

## Good
Code recipe exact (corner() timing/lengths/BGR→RGB/fade), clock delta flagged, gaps honest, no invented Hadi quote.

STATS: N-158,B047,REVIEW,15:28,15:28,1,8,8,0,3,2,3,pending-review,ravi,0,0,0,no,y
