# CTX-CODE-B042 — report (CODE pass, B042, row 2017)

Job: CTX-CODE-B042 · Beat: B042 ("Look at the houseboat and the cutter.") · Start 13:59:10 EST, report written 13:59:4x EST · HARD 3-MIN CAP (CODE family, fast lane).
Rule: report FIRST, flip row 2017, then beat-file edits last. json_writes=0. Never wrote any scene JSON/fragment/branch.

## Scripts read (all under ~/workspace/section-zero/assets-intake/)

| file | read | what it gave |
|---|---|---|
| flower/pair.py (19 lines, whole file) | y | THE B042 picture recipe: find_pair(t), focus blend, yellow tip rings, voice placement |
| flower/flower.py (whole file) | y | image38(t, focus): 13-ray flower, colours, plates, dimming, camera(1), export/mix |
| flower/scene/scene.py (defs only, grep) | y | ease/camera/project/ground/arrow/dot/render; camera(1) = settled pose |
| flower/vessels.json (houseboat + cutter entries) | y | pins + speed_offsets |
| flower/README.md | y | "houseboat and cutter differ by about 2.20 degrees in 3D, closer than any other pair"; both have own pins/leaders/endpoints/tags |
| flower/Beat-39.pdf | n — not opened (PDF; pair.py + flower.py carry the recipe; reviewer may open) |
| computer/reveal.py, render.py, fleet.py, local_surface.py, purpose_return.py, home_space.py, notes.py, concept_map.py | y (grep houseboat/cutter/pair) | NOT B042 authority — B049+ computer-section reuse of the pair (render.py:202 pair label offsets; purpose_return.py:126; notes.py:20 '52' "Identify houseboat and cutter at their neighboring tips") |
| computer/Direction-section-transcript.txt | y (grep) | L19: "The houseboat and the cutter came close on size, age, and speed." — the B043 argument, not B042's naming line |
| computer/Direction-from-boat-to-house.pdf | n — not opened (B043+ direction doc; not B042 picture recipe) |
| glaze/scene.py | n — DOES NOT EXIST at that path (glaze/scene/scene.py is the real path; B042 camera comes from flower/scene/scene.py camera(1), not glaze) |
| plans/context/HADI_WALKTHROUGH_20261211-1352.md | y | Step 5 (B041–B045), quoted below |

## Hadi walkthrough (mandatory source)

- Step 5, Hadi 2026-12-11 13:52: "Find two similar: cutter + houseboat (B041–B045). 'find another two that are similar which we pick cutter and houseboat and then we start to argue with their similarities as based on the transcript' — 'you already have my documents for all these beats ... the google doc'." — src: hadi-chat 2026-12-11 13:52

## Picture claims (from code — every line cited file:line)

1. **Settled flower, fixed camera.** The picture is `image38(7.28)` (pair.py:2) drawn through `cam=s.camera(1)` (flower.py:7) — a constant t=1 camera, so the camera does not move during B042. scene.py:14-19: yaw .86, dist 29.44975, pitch 5°, focal f≈4047.93, look ≈(-2.92, 2.82, 1.71).
2. **13 rays, origin z=2.20977.** `z=2.20977` (flower.py:8); `names` lists 13 vessels incl. houseboat + cutter (flower.py:16); every ray runs from origin dot (35,78,73) r=5 (flower.py:49) to its pin.
3. **Pair selection = green + dim.** `selected=n in ('cutter','houseboat')` (flower.py:31); selected rays green (32,95,77) once focus>.6, others ink (39,83,91) (flower.py:18,32); non-pair rays dim to 26% alpha at full focus: `strength=1-focus*.74` (flower.py:42); non-pair tags dim to 30%: `k*=1 if active else 1-.7*focus` (flower.py:47-48).
4. **Tags are cream plates, pair plates go teal.** `plate()` (flower.py:19-24): inactive fill cream (246,235,210), dark text (39,59,51); active fill teal (25,77,76), cream text (252,247,231). Tag positions: houseboat (371,478), cutter (583,494) (flower.py:17). Plates go active when focus>.55 (flower.py:46).
5. **Focus blend timing (beat-39 local seconds).** `focus=E(t,5.85,6.70)` (pair.py:5); `im=Image.blend(whole,selected,focus)` (pair.py:7). B042 voice `39-pair.wav` placed at 5.65 s into the beat-39 export (pair.py:19), so the blend runs 0.20–1.05 s into the B042 line; plates go active (focus>.55) ≈0.65 s in, rays fully green (focus>.6) ≈0.71 s in.
6. **Tip rings: pale yellow, one per vessel, staggered.** `for n,start in [('houseboat',6.2),('cutter',7.35)]` (pair.py:8); ring alpha `k*(1-E(t,start+.62,start+1.06))` with k easing in over 0.42 s (pair.py:9); ring at the ray tip `s.ground(data[n]['pin'],.13)` raised to `z+speed_offset` (pair.py:11); radius `4+7*alpha` px (pair.py:12); outline pale yellow (255,231,151), width 3 (pair.py:15). In B042-local time: houseboat ring 0.55–1.61 s, cutter ring 1.70–2.76 s after the voice starts.
7. **Pins.** houseboat pin [782.797, 571.862], speed_offset -1.14; cutter pin [789, 569], speed_offset -1.11 (flower/vessels.json:72-92). Tips sit 0.13 above ground (pair.py:11).
8. **Export.** `export(39,273,...7517,find_pair,[('39-search.wav',0),('39-pair.wav',5.65)])` (pair.py:19): 273 frames @30 fps = 9.1 s beat-39 export (B041 search + B042 pair), frames 7517+; score at .10 gain, voice levelled to voice-level.wav 95th pct (flower.py:66-69).
9. **Arrow drawing.** Each ray: cream underlay (248,231,198,240) width 7, colour line width 4 (6 when selected and focus≥.5), tip dot r=3 (flower.py:36-37); leader line from tip to tag, width 2, alpha 220 (flower.py:41).

## Gaps closed / narrowed

- CLOSED open_questions[1] ("Are the tip ring pulses visible in the cut at 720p?"): YES per code — rings exist, radius 4–11 px, ~1.06 s each, staggered houseboat then cutter (pair.py:8-15). Visibility at 720p still needs a C-pass frame check, but existence/timing are settled.
- NARROWED open_questions[0] ("Exact time of the dim to 0.1 s"): code gives the recipe (focus ramp 0.20–1.05 s into the line, plates active ≈0.65 s, rays green ≈0.71 s) but the cut-anchored exact time still needs a C pass — NOT closed.
- Gaps list: gaps[3] (C pass 0.1 s dim/green timing) stays open.

## OPEN conflicts (logged, never resolved)

- OPEN-1 (clock anchor): code-derived green time ≈0.65–0.71 s into the B042 voice. CLOCK.md anchors B042 cut t0 at 271.54 ("Look" onset) → green ≈272.2–272.25; final_clock.json key 42 anchors 271.833 → green ≈272.48–272.54. The two anchors differ by 0.29 s and the W pass eyeballed green ~272.0. Which anchor is right is a C/CLK measurement, not decided here.
- OPEN-2 (walkthrough scope vs export): Hadi's step 5 groups the cutter+houseboat similarity argument as B041–B045, but pair.py exports the pair picture as beat 39 = B041+B042 only, and the "size, age, and speed" argument sits in Direction-section-transcript.txt:19 (1:10, computer-section transcript) — i.e. the argument continues past B042. No contradiction with the B042 picture itself; the beat boundary for the argument is an OPEN item for PLAN.
- NOTE (not a conflict): computer/render.py:114-118 hides the cutter at progress 0 and blends its tip from the houseboat offsets, and purpose_return.py:126 reuses pair offsets (-80,40)/(80,39) — both are B049+ local-space reuse, not the B042 picture.

## Files changed by this job

- This report: plans/context/reports/CTX-CODE-B042.md (written first)
- Row 2017 flip (next) + `## PICTURE (from code)` section in plans/context/B042.md (last)

STATS new_items=9 sourced_items=9 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. B042 picture is image38(7.28) through fixed camera(1) — src: flower/pair.py:2; flower/flower.py:7; flower/scene/scene.py:14-19
2. Non-pair rays dim to 26% alpha, non-pair tags to 30%, at full focus — src: flower/flower.py:42; flower/flower.py:47-48
3. Focus blend runs beat-39 local 5.85–6.70, i.e. 0.20–1.05 s into the B042 line — src: flower/pair.py:5,7,19
4. Tip rings are pale yellow (255,231,151), radius 4–11 px, houseboat 0.55–1.61 s / cutter 1.70–2.76 s into the line — src: flower/pair.py:8-15
5. Houseboat tag (371,478) and cutter tag (583,494) go teal (25,77,76) with cream text when focus>.55 — src: flower/flower.py:17,19-24,46
