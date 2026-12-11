# CLOSE-CODE-B042 — add the PICTURE section (row 2069)

job: CLOSE-CODE-B042 · row 2069 · start 14:18 EST · end 14:19 EST
cap: 3 min. Report written FIRST, then beat-file edit, then row flips.

## Verdict being closed
REVIEW-CODE-B041-B042 (row 2059, 14:04–14:05): CTX-CODE-B042 effective NO — 5/5 claims OK, 0 wrong, BUT 0 bullets carried pass CTX-CODE-B042 in B042.md; no `## PICTURE (from code)` section existed (worker interrupted at 14:01 before the beat-file edit). The 9 picture claims verified fine against the code. This closer adds the PICTURE section from the worker report's claims, with line cites corrected to the exact lines the reviewer verified (worker cited several flower.py/pair.py lines ~2 low; content was right in every claim).

## Bullets to add (verbatim from CTX-CODE-B042.md claims 1–9, cites corrected per REVIEW-CODE-B041-B042)
1. picture settled flower fixed camera — image38(7.28) through cam=s.camera(1), constant t=1, camera does not move — src: flower/pair.py L2; flower/flower.py L10; flower/scene/scene.py L14-19 — pass: CTX-CODE-B042
2. picture 13 rays origin — z=2.20977, names lists 13 vessels incl. houseboat + cutter, every ray from origin dot (35,78,73) r=5 to its pin — src: flower/flower.py L10, L16, L27, L49 — pass: CTX-CODE-B042
3. picture pair selection green dim — selected = cutter/houseboat, green (32,95,77) once focus>.6, others ink (39,83,91); non-pair rays dim to 26% alpha (strength=1-focus*.74), non-pair tags to 30% (k*=1-.7*focus) — src: flower/flower.py L32, L40, L47 — pass: CTX-CODE-B042
4. picture tags cream plates teal pair — plate(): inactive fill cream (246,235,210), dark text (39,59,51); active fill teal (25,77,76), cream text (252,247,231); houseboat (371,478), cutter (583,494); plates active when focus>.55 — src: flower/flower.py L17, L19-24, L46 — pass: CTX-CODE-B042
5. picture focus blend timing — focus=E(t,5.85,6.70); blend runs 0.20–1.05 s into the B042 line (39-pair.wav at 5.65 s); plates active ≈0.65 s in, rays fully green ≈0.71 s in — src: flower/pair.py L5, L7, L16 — pass: CTX-CODE-B042
6. picture tip rings — houseboat 6.2 s, cutter 7.35 s (code clock); pale yellow (255,231,151), width 3, radius 4+7*alpha px; houseboat ring 0.55–1.61 s, cutter ring 1.70–2.76 s after the voice starts — src: flower/pair.py L8-15 — pass: CTX-CODE-B042
7. picture pins — houseboat pin [782.797, 571.862], speed_offset -1.14; cutter pin [789, 569], speed_offset -1.11; tips 0.13 above ground — src: flower/vessels.json L72-92; flower/pair.py L11 — pass: CTX-CODE-B042
8. picture export — export(39, 273, …) = 273 frames @30 fps = 9.1 s beat-39 export (B041 search + B042 pair), frames 7517+; score at .10 gain, voice levelled to voice-level.wav 95th pct — src: flower/pair.py L16; flower/flower.py L52-57 — pass: CTX-CODE-B042
9. picture arrow drawing — cream underlay (248,231,198,240) width 7, colour line width 4 (6 when selected and focus≥.5), tip dot r=3; leader line from tip to tag, width 2, alpha 220 — src: flower/flower.py L34-37, L41 — pass: CTX-CODE-B042
10. picture hadi step 5 — "find another two that are similar which we pick cutter and houseboat and then we start to argue with their similarities as based on the transcript" — code picks exactly cutter + houseboat — src: hadi-chat 2026-12-11 13:52 — pass: CTX-CODE-B042
11. OPEN-1 clock anchor — code-derived green time ≈0.65–0.71 s into the B042 voice. CLOCK.md anchors B042 cut t0 at 271.54 → green ≈272.2–272.25; final_clock.json key 42 anchors 271.833 → green ≈272.48–272.54. The two anchors differ by 0.29 s; which is right is a C/CLK measurement, OPEN — src: flower/pair.py L5; CLOCK.md B042; review/final_clock.json#42 — pass: CTX-CODE-B042
12. OPEN-2 walkthrough scope vs export — Hadi's step 5 groups the cutter+houseboat argument as B041–B045, but pair.py exports the pair picture as beat 39 = B041+B042 only, and the "size, age, and speed" argument sits in Direction-section-transcript.txt:19 — beat boundary for the argument is OPEN for PLAN — src: flower/pair.py L16; computer/Direction-section-transcript.txt L19 — pass: CTX-CODE-B042

## Gaps updated
- open_questions[1] (tip ring pulses visible at 720p?) — CLOSED by CTX-CODE-B042: YES per code — rings exist, radius 4–11 px, ~1.06 s each, staggered houseboat then cutter (pair.py:8-15). Visibility at 720p still needs a C-pass frame check, but existence/timing are settled.
- open_questions[0] (exact dim time to 0.1 s) — NARROWED, not closed: code gives the recipe (focus ramp 0.20–1.05 s, plates active ≈0.65 s, rays green ≈0.71 s) but the cut-anchored exact time still needs a C pass. gaps[3] stays open.

## Cites verified (wc -l + grep -n, this closer)
- flower/pair.py 16 lines: L2 whole/selected, L5 focus, L7 blend, L8-15 rings, L16 export (voice 39-pair.wav at 5.65 s) — all exist.
- flower/flower.py 65 lines: L10 camera(1)/z, L16 names, L17 locations, L19-24 plate, L27 origin, L32 selected/colour, L34-37 arrows, L40 strength, L41 leader, L46 plates active, L47 tag dim, L49 origin dot, L52-57 export/score — all exist.
- flower/scene/scene.py 189 lines: L14-19 camera (yaw .86, dist 29.44975, pitch 5°, focal f≈4047.93, look (-2.92, 2.82, 1.71)) — all exist.
- flower/vessels.json 92 lines: L72-92 houseboat/cutter pins + speed_offsets — all exist.
- No cite was dropped as non-existent. The worker's ~2-low line numbers were corrected to the reviewer-verified exact lines above.

## Files changed
- plans/context/reports/CLOSE-CODE-B042.md (this report, written first)
- plans/context/B042.md (## PICTURE (from code) section, 12 bullets; open_questions[1] closed, open_questions[0] narrowed; PASSES entry)
- plans/CTX_JOBLIST.md (rows 2069 and 2017 → done)
- TIMINGS.md + tldr/AGENT_LOG.md (start/end)

## STATS
STATS new_items=0 sourced_items=0 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
(No STATS row added by this closer — CTX-CODE-B042's row already exists from REVIEW-CODE-B041-B042.)

## CLAIMS
1. All 12 PICTURE bullets in B042.md now carry `pass: CTX-CODE-B042` — src: B042.md ## PICTURE (from code) — pass: CLOSE-CODE-B042 — maturity: raw
2. Every file:line cite in the section was verified to exist (pair.py 16 lines, flower.py 65, scene.py 189, vessels.json 92) — src: wc -l + grep -n, assets-intake/flower/ — pass: CLOSE-CODE-B042 — maturity: raw
3. open_questions[1] closed, open_questions[0] narrowed (gaps[3] stays open) — src: B042.md PROPOSED open_questions — pass: CLOSE-CODE-B042 — maturity: raw
4. Row 2069 flipped done 14:19 CLOSE-CODE-B042; row 2017 stays done (STATS row exists) — src: plans/CTX_JOBLIST.md rows 2069, 2017 — pass: CLOSE-CODE-B042 — maturity: raw
5. No STATS row added (CODE-B042's row already exists from the review) — src: plans/context/STATS.csv, CTX-CODE-B042 row, reviewer REVIEW-CODE-B041-B042 — pass: CLOSE-CODE-B042 — maturity: raw
