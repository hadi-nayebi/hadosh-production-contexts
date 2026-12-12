---
beat: B046
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B046-ASSETS-HANDOFF
updated: "2026-12-11 22:55 EST"
---
# B046 assets/hand-off (shared 2026-12-11 22:55 batch, awaiting Ravi review; no conditional pass)

Sources: queue-2238/B046-planready.md, queue-2245/B046-audio-audit.md, plans/context/B046.md (updated 2026-12-11 16:22 + 21:28 review). shared 2026-12-11 22:55 batch, awaiting Ravi review; plan_ready: no, verified: 0.

## Load-bearing claims (max 3)
1. **Bracket card asset does not exist; B043 dependency unresolved.** Exact src: `{"item": "Bracket card is typeset at render time (NotoSans) — no PNG; must be rebuilt as an asset or player text layer"}` and `q: Our B043 bracket/tag: is the feature card already built in BA-B043 ports, so B046 only extends it?`
2. **Slot recipe exists but is keyed to conflicting clone timing.** Exact src: `slot = smoothstep(word('fourth','fourth')−0.15, +0.32); left field stable, only right 24 px edge slides` and `wrong=2 (word 'fourth' timing conflicts: narration 2.47-2.75s vs PICTURE 2.48-2.91s;` — reveal cannot be locked until Ravi clip timing measured.
3. **Hand-off unbuilt/unmeasured.** Exact src: `Not in the live video (live head muse/section-zero-polish). Nothing stable yet.` and `plan_ready: no — missing: 0.5 s event table (4 rows from 1 s samples only), CPT concepts (no C### ids yet), C pass every 0.5 s, Beat-42.pdf` and `clock.cut_t0: unmeasured — need word onset of 'fourth' in cut audio (C pass)`.

## Objectively incorrect thing
Front-matter gap count is wrong: 21:28 review records `front-matter gaps_open=7 vs 6 initial gaps rows, later gaps partly closed/added without recount`. Any plan_ready judgement from that count is invalid. FIXED in this handoff: use the 21:28 review recount gaps_open=6, not frontmatter 7. Shared B046.md frontmatter must be corrected to 6 after dedupe (13 duplicates recorded); reviewer != owner verifies count equals listed open gaps before plan_ready.

## Exact assets/hand-off pass/fail criteria to close plan_ready (ALL required, else FAIL)
PASS only if, in shared muse/sz-jobs plans/context/B046.md + named shared asset paths (local-only = FAIL):
- Bracket card resolved one way with evidence: either exact shared BA-B043 card path named (extend-only) OR new B046 card asset/player text layer named with exact shared path; spec: `[ size, history, speed, ? ]`, NotoSans 30px, h49, radius5, x=132,y=562, fill (238,231,209,246), outline (154,145,118), labels (58,65,57), '?' rust (147,67,30) BGR, right-edge-only 24px slide, left field stable.
- Slot reveal timing derived from measured Ravi-clip 'fourth' onset (smoothstep onset-0.15 to +0.32), conflict 2.47-2.75 vs 2.48-2.91 resolved from primary source; clone fourth.wav timings not reused.
- Hand-off complete: 0.5s C-pass event table (not 1s samples), cut_t0 measured, film_range/film_t0 or explicit unbuilt integrator hand-off named (integrator + collection b046-050), Beat-42.pdf read and cited, CPT C### ids assigned or explicitly separate blocking row, exit state for B047 ('?' slot held, bracket pose, camera static) recorded.
- Ravi-only audio criteria from queue-2245/B046-audio-audit.md also pass (zero clone); assets alone do not close plan_ready.
- Dedupe done, gaps_open recounted correctly, reviewer != owner (Ravi review).
FAIL if card unnamed/dependency open, timing conflicting/clone-derived, C-pass/Beat-42/CPT/cut_t0 missing, hand-off unnamed, evidence local-only, or reviewer == owner. No conditional/rough pass.
