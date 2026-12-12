---
beat: B048
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B048-FIXPACKET
updated: "2026-12-11 23:05 EST"
---
# B048 fix packet (apply-ready edits / measurement steps / ruling questions)

Sources: stage-2300/B048-gapclosure.md (8 gaps) + stage-2250/B048-{planready,audio-audit}.md + stage-2255/B048-assets-handoff.md, all against stale local context (updated 2026-12-11 15:49, plus 21:28 review); NOT verified against shared muse/sz-jobs, zero GitHub/Drive calls. No self-review verdict; Ravi reviews. Nothing below closes a gap until applied in shared plans/context/B048.md and reviewer≠owner confirms.

## Load-bearing claims (3)
1. 8/8 gaps get an exact next action below; 0 are closed by this packet (gaps_closed:0).
2. Only row 7 needs a Ravi assignment ruling; rows 1–6, 8 are executable/measurement steps, with row 6 escalating to Ravi only if CLOCK.md t0 is disputed.
3. Ravi-only stays FAIL/unauditable until row 1 proves a named Ravi clip; `voice/entry.wav` identity is unproven.

## Per-gap fix
| # | Gap | Exact apply-ready edit / measurement step, or ruling question |
|---|---|---|
| 1 | `voice/entry.wav` identity unproven; no Ravi clip named | Measurement/generation step (B048-AUDIO-RAVI): name or generate Ravi clip for exact line "Let's step inside the computer and look at our map another way."; record shared path/id, duration, word times. Then edit shared B048.md: OLD `voice/entry.wav` (in assets list) → NEW `Ravi take <shared-path/id> (duration <measured>s; word times <measured>)` — or, if entry.wav is proven Ravi by reviewer≠owner listening audit, `voice/entry.wav — Ravi identity confirmed by <reviewer, date, method>`. Never assume entry.wav is Ravi from filename. Check against narration clock 300.96–303.98 (CLK-ALL "Let's" 300.86 → "way." 303.88); uncertain identity = hard FAIL. |
| 2 | Unbuilt; CRT/room assets unverified on shared | Measurement step (B048-ASSETS-SHARED): for each of CRT `mesh.npz`, `crt.blend` (77 parts), `room-extension.jpg` (1280×720 pano), record on shared muse/sz-jobs: exact path + size/hash, or `MISSING on shared` as named blocker. Edit B048.md assets line: OLD `Assets: CRT mesh.npz / crt.blend (77 parts), room-extension.jpg, voice/entry.wav` → NEW table `asset / shared path / size / hash / status` with measured values only; no local-only substitutes. |
| 3 | Void/dot JSON-layer spec absent (recipe only) | Apply-ready spec edit: add to shared B048.md a JSON-layer spec (never a plate) with fields filled from sources: centre (640,360); dot radius 2.3→4.95px; disk/glow colours with explicit channel order (row 4 values); glass-portal alpha ramp; full-void trigger eye within .15 of glass; camera level dolly, focal 1480, entry_start = word "step" − 0.10s, 6.0s move + 0.90s hold; bracket `[ size, history, speed, ? ]` fade entry_start−.75→−.13. Any field not in sources (exact alpha-ramp values) marked `TBD-measure`, not invented. Do not import `computer/reveal.py` (B049+) into B048. |
| 4 | Dot colour channel order: (193,221,195) as both RGB and BGR | Apply-ready edit (source-supported): PICTURE states `disk BGR (193,221,195) = RGB (195,221,193)`. Edit B048.md: OLD `single pale-green dot (193,221,195)` → NEW `single pale-green dot RGB (195,221,193) [= BGR (193,221,195)]`. Apply same explicit channel order to every colour in row-3 spec. |
| 5 | Picture-vs-narration clock: narration ends 303.98, picture ~307.9; no 0.5s table/C pass | Measurement step (B048-HANDOFF-BOUNDARY): C pass at 0.5s steps 303.5,304.0,…,308.0 (10 frames) on primary cut; record per frame: dot radius/centre, void state, B049-start picture event. Lock ONE picture boundary (not last word). Edit B048.md (mirror B049.md): OLD `Reconcile B048/B049 boundary: narration ends 303.98, picture ends ~307.9` → NEW `B048 end / B049 start (picture) = cut <measured single value> (C pass <date>); narration end 303.98 retained as narration clock only`. Write the 0.5s event table from these frames. |
| 6 | OPEN-2 anchor residual +0.31s: flash-anchored entry 301.27 vs CLOCK.md 300.96 | Measurement step: re-anchor entry take to one t0; recompute every PICTURE cut time in B048.md from that t0 and list old→new per time (delta must be uniform; non-uniform delta = stop and escalate). Edit: OLD `OPEN-2 — anchor residual: flash-anchored t0 264.20 puts the entry take at cut 301.27 vs CLOCK.md measured 300.96 (+0.31)` → NEW `Anchor: t0=<chosen>, entry take cut <recomputed>; all PICTURE times re-derived (table below); OPEN-2 closed`. Escalate to Ravi ruling only if CLOCK.md t0 itself is disputed: options (A) CLOCK.md 300.96 anchor, (B) flash t0 264.20 anchor; recommendation A, as CLOCK.md is the measured clock other beats cite. |
| 7 | CPT B046–B050 not written; no C### ids; C pass owed | RULING QUESTION for Ravi: who owns CPT pass B046–B050 and in what id block? Options: (A) Ravi assigns owner:noema, next free C### block stated by Ravi; (B) Ravi/other owner writes CPT, Noema only cites ids; (C) defer CPT and keep plan_ready:no explicitly. Recommendation: A with Ravi stating the id block, so ids are not invented/colliding (same ruling as B047 row 7 — one CPT pass covers both). C-pass part is row 5 measurement, owner:noema. Edit after assignment: OLD `CPT concepts for B046–B050 not written; no C### ids to cite yet.` → NEW `CPT: C<assigned ids> (see CPT pass <path>)`. |
| 8 | `doc_comments.py` missing; HADI quotes unverified H-pass cites | Measurement/edit step: search shared sources for the HADI quotes' primary source; for each quote either (a) replace cite with exact shared source path+line, or (b) delete quote from B048.md. Edit: OLD `doc_source_missing: doc_comments.py … quotes stand as H-pass cites, unverified this pass` → NEW per quote `src: <shared path:line, verified <date>>` or quote removed with note `removed <date>: no primary source found`. No quote stays on an unverified cite. |

## One objectively-incorrect thing found + corrected
Dot colour as written is self-contradictory: the same triple (193,221,195) cannot be both the RGB value (PROPOSED) and the BGR value (PICTURE). Corrected in row 4 using the source's own conversion: RGB (195,221,193) = BGR (193,221,195); the PROPOSED line's bare triple is replaced with the explicit RGB value.

Status: shared-awaiting-review, plan_ready:no, verified:0, gaps_closed:0, duplicates:0. Ravi reviewer.
