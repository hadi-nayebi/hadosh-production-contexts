---
beat: B047
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B047-FIXPACKET
updated: "2026-12-11 23:05 EST"
---
# B047 fix packet (apply-ready edits / measurement steps / ruling questions)

Sources: stage-2300/B047-gapclosure.md (8 gaps) + stage-2250/B047-{planready,audio-audit}.md + stage-2255/B047-assets-handoff.md, all against stale local context (updated 2026-12-11 15:49); NOT verified against shared muse/sz-jobs, zero GitHub/Drive calls. No self-review verdict; Ravi reviews. Nothing below closes a gap until applied in shared plans/context/B047.md and reviewer≠owner confirms.

## Load-bearing claims (3)
1. 8/8 gaps get an exact next action below; 0 are closed by this packet (gaps_closed:0).
2. Only rows 3, 7, 8 need a Ravi ruling; rows 1, 2, 4, 5, 6 are executable/measurement steps once shared/primary access is used.
3. Ravi-only stays FAIL/unauditable until row 1 supplies a named Ravi clip (clone only at present).

## Per-gap fix
| # | Gap | Exact apply-ready edit / measurement step, or ruling question |
|---|---|---|
| 1 | Clone only: `workshop/voice/perpendicular.wav`, no Ravi clip | Measurement/generation step (B047-AUDIO-RAVI-1): locate or generate Ravi clip for exact line "Where could its arrow go? There's no direction left in this room that's perpendicular to all three."; record shared path/id, duration, word times for `go?` and `perpendicular`. Then edit shared B047.md: OLD `Line + clone take workshop/voice/perpendicular.wav (go? 0.83–1.31 s; perpendicular 3.54–4.26 s after line start in ending timeline)` → NEW `Line + Ravi take <shared-path/id> (duration <measured>s; go? <measured>–<measured>s; perpendicular <measured>–<measured>s after line start); clone workshop/voice/perpendicular.wav removed from B047 timeline`. Placeholders must be measured values, never copied clone timings. Ravi (reviewer≠owner) audits voice identity; uncertain = FAIL. |
| 2 | Unbuilt; player line layers unnamed | Apply-ready spec edit (B047-ASSETS-1), add to shared B047.md asset table with one row per layer, columns `layer_id (shared) / geometry / timing / colour / width`: (a) 3 corner() strokes len .63/.76/.50, draw 0.45s staggered 0.15s, width 3, start=word('perpendicular')−0.16, end=entry_start−0.15, fade in 0.25s / out last 0.65s; (b) right-angle marks axes 0,1 only, size .16, start+.40→+.92, width 2, BGR(135,141,94); (c) bracket `[ size, history, speed, ? ]`, '?' stays all beat; (d) base settled flower(1068), fixed camera, no move. Fill `layer_id` only with real shared ids when created; recipe text alone does not close this row. |
| 3 | OPEN-1 colour: single vs coloured axes | RULING QUESTION for Ravi: strokes colour = (A) single muted-green RGB(78,120,112) [= BGR(112,120,78) in recipe] for all three strokes, or (B) coloured History/Size/Speed axes (no RGB values in sources)? Recommendation: A — it is the only option with exact source values (workshop/ending.py:94-113 via stage-2255); B cannot be applied until someone supplies three exact RGB triples. On ruling, edit B047.md: OLD `Open: single axis colour (cut) vs our coloured History/Size/Speed axes` → NEW `Colour ruling (Ravi, <date>): <A: single RGB(78,120,112) all strokes / B: History=<RGB>, Size=<RGB>, Speed=<RGB>>; OPEN-1 closed`. |
| 4 | OPEN-2 first stroke frame: code 298.58 vs W first-seen cut@299.0 | Measurement step (in B047-HANDOFF-1): C pass on primary cut at 0.5s steps 295.0,295.5,…,301.5 (14 frames), plus frame-step 298.0–299.5 to find exact first stroke frame; record per frame: strokes visible Y/N, right-angle marks Y/N, bracket/'?' state, flower frame. Edit B047.md: OLD `code says strokes begin cut 298.58` / `W pass first saw strokes at cut@299.0` → NEW `C pass (<date>): first stroke frame cut <measured>; strokes-gone frame cut <measured>; OPEN-2 closed`. Do not average 298.58 and 299.0. |
| 5 | No 0.5s event table; no CPT C### ids; no C pass | Measurement step: from row-4 C pass, write 0.5s event table rows 295.0–301.5 (14 rows: time, narration word, strokes, marks, bracket, camera) replacing `5 rows from 1 s samples only`. CPT part: see row 7 ruling. Edit plan_ready line only when both exist: OLD `plan_ready: no — missing: 0.5 s event table (5 rows from 1 s samples only), CPT concepts (no C### ids yet), C pass every 0.5 s` → NEW listing only items still missing after measurement. |
| 6 | End conflict 300.10 vs 300.9 vs 301.0 | Measurement step: same C pass (rows 4–5) records last B047 frame (bracket/'?' + flower, no camera move) and first B048 turn frame; lock ONE boundary value. Edit B047.md (mirror B048.md): replace all three end values with `B047 end / B048 start = cut <measured single value> (C pass <date>); entry_start=<measured>`. Until measured, no value is preferred — 300.10 (CLOCK.md), 300.9 (final_clock "47"), 301.0 (B048 turn after) stay listed as candidates, none deleted. |
| 7 | TEACHES pending CPT; no C### id (CPT only B001–B020) | RULING QUESTION for Ravi: who owns CPT pass B046–B050 and in what id block? Options: (A) Ravi assigns owner:noema, next free C### block stated by Ravi; (B) Ravi/other owner writes CPT, Noema only cites ids; (C) defer CPT and keep plan_ready:no explicitly. Recommendation: A with Ravi stating the id block, so ids are not invented/colliding. Concept to register verbatim: `no fourth perpendicular direction exists in 3D`. Edit after assignment: OLD `TEACHES: (pending CPT) … no C### id yet` → NEW `TEACHES: C<assigned> — no fourth perpendicular direction exists in 3D`. |
| 8 | Duplicate "sloopy" quote also in B050.md:83; misplaced-risk Hadi quotes | RULING QUESTION for Ravi: 2026-12-07 04:01 "sloopy" quote stays in (A) B047 only, delete from B050; (B) B050 only, delete from B047; (C) both, with explicit cross-reference justifying duplication. Recommendation: B or A — whichever beat the quote's source context supports; sources here do not prove B047-specificity, so do not keep both silently (C only with written justification). Apply edit: in the losing file replace quote with `see <winning beat>.md (deduped <date>, Ravi ruling)`; same dedup/reassign check for the other misplaced-risk Hadi quotes before any use. |

## One objectively-incorrect thing found + corrected
"Cut range ≈ 295.43–301.0 (final_clock "47" 295.433–300.9 agrees" is arithmetically false: 301.0 − 300.9 = 0.10s, so final_clock does not agree with the 301.0 end. Corrected in row 6: three distinct candidate ends (300.10 / 300.9 / 301.0, spread 0.90s), none treated as agreeing until the C pass locks one.

Status: shared-awaiting-review, plan_ready:no, verified:0, gaps_closed:0, duplicates:0. Ravi reviewer.
