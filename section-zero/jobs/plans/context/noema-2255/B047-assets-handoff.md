---
beat: B047
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B047-ASSETS-HANDOFF
updated: "2026-12-11 22:55 EST"
---
# B047 assets + hand-off spec (shared 2026-12-11 22:55 batch, awaiting Ravi review)

Sources read locally only: queue-2238/B047-planready.md, queue-2245/B047-audio-audit.md, stale local `~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B047.md` (frontmatter `updated: "2026-12-11 15:49"`). Verified against local context copy above; shared 2026-12-11 22:55 batch, awaiting Ravi review; no conditional pass.

## Load-bearing claims (max 3, exact source quotes)

1. Assets are unbuilt and player layers are unnamed: "Not built. Live video ends at B039 (live branch muse/section-zero-polish, head cc698c6); no B047 entry in any fragment of the local live copy" and "Open: single axis colour (cut) vs our coloured History/Size/Speed axes; strokes are drawn, need player line layers — src: workshop/ending.py:108"
2. The asset recipe to implement is exact, not generic: "Recipe corner(): start word('perpendicular')−0.16, end entry_start−0.15; strokes len .63/.76/.50, draw 0.45 s staggered 0.15 s, BGR(112,120,78) w3; right-angle marks size .16 for axes 0,1 over start+.40→+.92, BGR(135,141,94) w2; fade in 0.25 s, out last 0.65 s — src: workshop/ending.py:94-113" on "Base picture is the settled selected flower frame flower(1068) — fixed camera, no move in B047"
3. Hand-off boundary is unlocked: "plan_ready: no — missing: 0.5 s event table (5 rows from 1 s samples only), CPT concepts (no C### ids yet), C pass every 0.5 s" and "'?' stays in bracket all beat; no camera move; B048 turn starts after 301.0" vs "cut 295.46–300.10 (CLOCK.md CLK-ALL: "Where" 295.36 → "three." 300.00; final_clock "47" 295.433–300.9)"

## Exact assets pass/fail criteria to close plan_ready (assets portion)

PASS only if ALL hold, evidenced in shared `plans/context/B047.md`:
- Named shared player line-layer assets/ids exist for: three corner() strokes (len .63/.76/.50, draw 0.45 s staggered 0.15 s, width 3), right-angle marks axes 0,1 only (size .16, start+.40→+.92, width 2), bracket `[ size, history, speed, ? ]`, and settled flower(1068) base frame; each with shared path/id, not local-only.
- Colour ruling recorded by reviewer != owner: single muted-green RGB (78,120,112) for all three strokes vs coloured History/Size/Speed axes (OPEN-1 closed, one choice, no both).
- Timing locked to audio: stroke start = word('perpendicular')−0.16 and end = entry_start−0.15 against the Ravi-only clip (see B047-AUDIO-RAVI-AUDIT; context B047.md cites clone take `workshop/voice/perpendicular.wav`, which does NOT satisfy Ravi-only — Ravi clip still unverified), fade in 0.25 s / out last 0.65 s.
FAIL if: any layer unnamed/missing/local-only, colour OPEN-1 unresolved, camera move added in B047, bracket '?' closes/changes, or assets claimed from recipe text alone without shared ids. Uncertain = FAIL.

## Exact hand-off pass/fail criteria to close plan_ready (hand-off portion)

PASS only if ALL hold, evidenced in shared `plans/context/B047.md` (mirrored in B048):
- One single B047 end / B048 start time locked (resolving 300.10 vs 300.9 vs 301.0) via C pass every 0.5 s from 295.0–301.5 on primary cut, with exact first stroke frame (OPEN-2: code 298.58 vs W first-seen cut@299.0) and strokes-gone frame.
- 0.5 s event table completed (not 5 rows from 1 s samples) and CPT concepts with C### ids present.
- Hand-off state explicit: bracket/'?' state, flower frame, no-camera-move end state, and B048 entry_start/CRT-dolly start value handed over numerically.
FAIL if: multiple end times remain, C pass/CPT owed, reviewer == owner, or result not in shared 2026-12-11 22:55 batch, awaiting Ravi review. No conditional/rough pass.

## One objectively-incorrect thing

Cut-range agreement claim is false as written: "Cut range ≈ 295.43–301.0 (final_clock "47" 295.433–300.9 agrees" — 301.0 ≠ 300.9, so final_clock does not agree with the stated end; one of the two ends must be corrected before hand-off lock. (Also noted in-file: duplicate 2026-12-07 "sloopy" quote in B050.md:83, dedup owed.)

Status: shared-awaiting-review (shared 2026-12-11 22:55 batch, awaiting Ravi review), plan_ready:no, verified:0, gaps_closed:0, duplicates:0.
