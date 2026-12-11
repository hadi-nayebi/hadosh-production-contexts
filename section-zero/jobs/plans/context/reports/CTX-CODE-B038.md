# CTX-CODE-B038 — report (row 2055, FAST lane, HARD 3-min cap)

- Job: CTX-CODE-B038, beat B038, pass CODE, row 2055
- Start: 14:03:55 EST, end: ~14:06 EST (TZ=America/New_York date)
- Authority package (SOURCE_MAP.md L12): `glaze/` — `glaze/spatial.py` (26 lines), `glaze/scene/scene.py` (188 lines), `glaze/scene/style.py`, `glaze/production-notes.md`, `glaze/checkpoint.json`, `glaze/scene/README.md`.
- Live fragment: `b036-040.json` on `muse/section-zero-polish` verified 200 via gh.py (sha d36ccde9…, matches B038.md STABLE blob). authority_read: y.
- Cut↔glaze clock anchor: space.mp4 frame 0 ≈ cut 238.37 (B036 @238.367, INTAKE.md L222); frame 367 = q 0 ≈ cut 250.60 ≈ B038 cut voice start 250.64 (CLOCK.md). So cut t ≈ 238.37 + i/30; q ≈ cut t − 250.6. During B038 glaze clock is pinned at 14.0 (interp saturates at t 6.6), lift = 1, camera settled (u = 1).
- Hadi walkthrough (mandatory, B036–B070): step 2 "Two similar arrows split (B037–B038)" — "these two arrows that they were pointing the similar directions they start to differentiate one goes above one goes down" — "their marks in the on the tray stays the same as they move up and down in the speed" — src: hadi-chat 2026-12-11 13:52. Code confirms the split exactly (claim 3 below). No conflict with cut/transcript found this pass.

## What this pass adds
- `## PICTURE (from code)` section in plans/context/B038.md: objects, camera, colours, timings (glaze clock → cut t), every line with a verified `file:line` cite.
- Corrects the earlier review note (REVIEW-C-B038-CLK-B044) that "glaze/spatial.py does not exist": it DOES exist (26 lines, verified by ls + read); the foot/corner formulas are at `glaze/spatial.py:18`, drawn at `glaze/scene/scene.py:137-148`. The reviewer's fallback cite `scene.py:81,180` was the lift line + the t<1.35 blend, not the foot draw.
- Gaps closed: (1) CODE authority package read + cited with file:line (was pointer-only PROPOSED chatgpt_sources); (2) foot-line/bracket timing formulas verified against C-pass cut frames (foot off ~255.4 vs frames gone 255.5 ✓; bracket on ~255.7–256.2 vs frames ~256.5 ✓); (3) chip source: grep finds NO "chip" anywhere in glaze/ code/docs — confirms open question that [6,2,3] comes from another layer/package, not glaze.

## STATS
`STATS new_items=14 sourced_items=14 events_added=0 gaps_closed=3 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no`
(new_items = 14 PICTURE rows; all carry a verified file:line src; no event rows added — CODE pass writes PICTURE, not EVENTS; plan_ready still no — CONCEPTS ids + Hadi chat wording still open.)

## CLAIMS
1. `glaze/spatial.py` exists (26 lines) and carries the B038 timing formulas at line 18: `extra=.30*E(q,.58,1.76)`, `foot=E(q,.25,.55)*(1-E(q,4.15,4.8))`, `corners=(E(q,5.05,5.56)*(1-E(q,7.1,7.6)),E(q,6.82,7.4))`, `sweep=E(t,.25,4.15)` — src: glaze/spatial.py:18.
2. Camera is fixed for the whole of B038 in the code: `spatial.py:9` ("Beat 35 is the only camera move"), `scene.py:17-28` camera() with u=ease(t,1.15,6.05)=1 settled — yaw 0.86 rad (49.27°), pitch 5°, dist 29.45, f≈4048 — src: glaze/spatial.py:9; glaze/scene/scene.py:17-28.
3. The walkthrough split is in the code: speedboat tip z = grid + .78*blend (+extra), houseboat tip z = grid − 1.14*split2, blend=1 during B038 — one above, one below the lifted grid — src: glaze/scene/scene.py:127-131. Coloured arrows cream underlay w9 + boat colour w6 (speedboat (153,77,31), houseboat (29,87,76)) — src: glaze/scene/scene.py:132-134.
4. "Its mark stays put": orange dashed foot line + ellipse ring at the speedboat tray pin, drawn at `scene.py:137-141` (colour (169,80,26), ring x±9 y±4 w3); timing foot on q .25–.55 (cut ~250.9–251.2), off q 4.15–4.8 (cut ~254.8–255.4) — matches C-pass frames (clear 252.5–255.0, gone 255.5) — src: glaze/spatial.py:18; glaze/scene/scene.py:137-141.
5. Right-angle brackets ("perpendicular"): drawn at `scene.py:142-148` (step .21 along axis + .21 up, colour (19,74,77) w4); corner 0 on q 5.05–5.56 (cut ~255.7–256.2), corner 1 on q 6.82–7.4 (cut ~257.4–258.0) — matches C-pass bracket appearing ~256.5, present through 258.0 — src: glaze/spatial.py:18; glaze/scene/scene.py:142-148.

## Also verified (in PICTURE rows, not separate claims)
- Lifted grid fully up during B038: lift=ease(14,6.88,10.48)=1, height 2.07977, z=.13+2.08=2.21; span 2.43; glow (59,166,231) w6 blur 4, core (10,76,103) w3, highlight w2 — src: scene.py:81,95-112.
- Speed axis: dashed shaft + arrow (16,66,77), 'Speed' + 'Reference speed' labels — src: scene.py:122-126. The extra vertical arrow in spatial.py:21-23 has alpha=1−E(lift,.05,.75)=0 during B038 (faded out) — src: spatial.py:20-23.
- Boat art: 19-view sequences, view index k=18*u=18 settled, width 190 px, name label under hull, leader line + blurred tray shadow — src: scene.py:150-161.
- No chip drawn anywhere in glaze/: grep "chip" over glaze/*.py, *.md, *.json returns nothing — [6,2,3] chip source still open (other package).
- checkpoint.json: end_beat 37, camera yaw 0→49.27°, pitch 61→5°, grid_lift_after 6819 — src: glaze/checkpoint.json.
- production-notes.md:11 — "Signed height above or below the reference plane encodes speed. Keep the effects behind vessels, names and teaching marks."

## Files actually changed
- plans/context/reports/CTX-CODE-B038.md (this report, written first)
- plans/CTX_JOBLIST.md row 2055: pending → RUNNING 14:02 → done
- plans/context/B038.md: `## PICTURE (from code)` section added (beat-file edit last)
- No scene JSON, fragment, asset, or branch touched. json_writes=0.

## Playbook defects
- None. Note for CTX.md: the REVIEW-C-B038-CLK-B044 "spatial.py does not exist" note was wrong — spatial.py exists at glaze/spatial.py (26 lines). Reviewers should `ls` before declaring a file missing.
