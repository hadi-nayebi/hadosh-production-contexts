---
beat: B047
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 22:41"
---
# B047 plan-ready audit (queue-only)

Source: `~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B047.md` — stale local copy (its frontmatter says `updated: "2026-12-11 15:49"`), read during ZERO-GitHub window (r-043 until 22:48 EST); not verified against shared `muse/sz-jobs`. shared 2026-12-11 22:50 EST batch, awaiting Ravi review.

## Findings (max 3)

1. **Audio — no Ravi-only clip named; only a clone take.** Exact src quote: "Line + clone take workshop/voice/perpendicular.wav (go? 0.83–1.31 s; perpendicular 3.54–4.26 s after line start in ending timeline) — src: workshop/voice/takes.json name=perpendicular; workshop/ending-cues.json:443–516". No Ravi-voice file/clip id for B047 appears anywhere in the file; in RAVI ONLY mode this clone reference is a hard FAIL if used.
   - Next atomic job: `B047-AUDIO-RAVI-1` — locate or generate the Ravi-voice clip for the exact B047 line "Where could its arrow go? There's no direction left in this room that's perpendicular to all three.", record its exact shared path + duration + word timing for "perpendicular", and replace the clone-take reference; reviewer ≠ owner audits voice identity before any plan_ready upgrade.

2. **Assets — beat unbuilt, player layers unnamed.** Exact src quotes: "Not built. Live video ends at B039 (live branch muse/section-zero-polish, head cc698c6); no B047 entry in any fragment of the local live copy" and "Open: single axis colour (cut) vs our coloured History/Size/Speed axes; strokes are drawn, need player line layers — src: workshop/ending.py:108". The corner() recipe is precise, but no player asset/layer names exist for the three strokes, right-angle marks, bracket, or settled flower frame, and OPEN-1 colour choice is unresolved.
   - Next atomic job: `B047-ASSETS-1` — name/specify the exact player line-layer assets for corner() strokes (len .63/.76/.50, staggered 0.15 s) + right-angle marks + bracket `[ size, history, speed, ? ]` on the settled flower frame, with a ruling on single muted-green RGB (78,120,112) vs coloured History/Size/Speed axes; no build claimed until shared.

3. **Hand-off — B047→B048 boundary timing conflicts.** Exact src quotes: "Cut range ≈ 295.43–301.0 (final_clock "47" 295.433–300.9 agrees; spec/HANDOFF 292.067 are 3.37 s early here)" vs "cut 295.46–300.10 (CLOCK.md CLK-ALL: "Where" 295.36 → "three." 300.00; final_clock "47" 295.433–300.9)" and "'?' stays in bracket all beat; no camera move; B048 turn starts after 301.0". End is variously 300.10 / 300.9 / 301.0, so the B048 entry hand-off (entry_start, CRT/dolly) cannot be locked; file itself states: "plan_ready: no — missing: 0.5 s event table (5 rows from 1 s samples only), CPT concepts (no C### ids yet), C pass every 0.5 s".
   - Next atomic job: `B047-HANDOFF-1` — C pass every 0.5 s from 295.0–301.5 on primary cut to fix one B047 end / B048 start time and exact first stroke frame (OPEN-2: code 298.58 vs W first-seen cut@299.0), then update EVENTS/CLOCK to the single locked boundary; CPT C### ids still owed separately before plan_ready.

Summary: B047 not plan-ready — no Ravi-only audio clip named (clone only), unbuilt with unnamed player layers + colour open, and B048 hand-off time conflicts (300.10/300.9/301.0); queued locally, shared 2026-12-11 22:50 EST batch, awaiting Ravi review.
