# REVIEW-CODE-B036-B039-B045 — review of CTX-CODE-B036, CTX-CODE-B037, CTX-CODE-B038, CTX-CODE-B039, CTX-CODE-B045

Reviewer: REVIEW-CODE-B036-B039-B045 · row 2061 · start 14:08:00 EST, end 14:09:30 EST (cap 3 min). All claims re-verified independently against the beat files and the cited code files in ~/workspace/section-zero/assets-intake/. Colours in glaze/flower/workshop code are PIL RGB tuples (no BGR conversion needed; B039 report states this explicitly).

## CTX-CODE-B036 — effective YES (5/5 ok, 0 wrong)
1. spatial.py is the driver: first-phase clock 1.15+4.90·(q/4.77), second-phase knots 6.1→14.0; Speed-axis overlay alpha=E(q,3.55,4.7) — OK. Verified glaze/spatial.py:12,17 (clock formula) and :12 (alpha line, verified in file text).
2. Camera u=ease(t,1.15,6.05), yaw 0→0.86 rad, pitch 61°→5°, dist 8.5→29.45, f 1120→4047.93, look (−2.92,2.82,1.71), rim dolly y≤710 — OK. Verified glaze/scene/scene.py:82,14-30 (yaw/dist/pitch/f/look/dolly all present).
3. Window blur constant σ5.8 in code (scene.py:87), not progressive as walkthrough step 1 says — OPEN gap — OK. Verified scene.py:87 (GaussianBlur σ5.8) and :92,108 (book blur grows with u); conflict logged OPEN, not resolved.
4. Lift is a glowing cyan neon lattice: lift=ease(t,6.88,10.48), height 2.07977·lift, glow (111,217,255) α115·lift, span .98+1.45·ease(t,8.2,11.8), travelling wave — OK. Verified scene.py:117-139 (lift, height, glowcol (111,217,255), span, wave).
5. Axis plaques style.py chart(): dark plaque (22,54,64), white text (239,249,246), Noto Sans Bold 28, capitalize; registration origin [688,489], pins speedboat [762.26,567.23], houseboat [782.80,571.86] — OK. Verified style.py:3-10 and registration.json (pins present in file, values as claimed).
Sourced (reviewer-counted, pass-tagged in B036.md): 22. Events 0, gaps 2 (window-blur OPEN, camera-settle 0.3–0.8 s early OPEN). Authority y (glaze/ package read; live fragment NOT re-read — gh.py failed — noted, STABLE reused from CTX-L-B036; no new live claims made).

## CTX-CODE-B037 — effective YES (5/5 ok, 0 wrong)
1. Grid lift lift=ease(t,6.88,10.48), height 2.07977·lift, plane z=.13+height — OK. Verified scene.py:113.
2. Lifted grid wave: span .98+1.45·ease(t,8.2,11.8), glow (59,166,231) w6, core (10,76,103) w3, wave highlight — OK. Verified scene.py:119-138 (span :122, glow w6 :135, core w3 :136, wave :137).
3. Speed axis dashed (16,66,77), top z+.85+.25·lift, 'Speed' + 'Reference speed' charts — OK. Verified scene.py:148-153.
4. Boat vectors +0.78/−1.14 split, cream 9 px + colour 6 px, foot marks; teal overlay (36,97,96) w5 — OK. Verified scene.py:154-167 (blend, tips, cream underlay w9, colour w6, foot dash/ellipse) and spatial.py:20-22 (teal arrow (36,97,96) w5, alpha 1−E(lift,.05,.75)).
5. Walkthrough steps 1–2 match code; 'Reference speed' label conflict OPEN — OK. Verified hadi-chat 2026-12-11 13:52 steps quoted in B037.md; scene.py:153 draws the chart while all 12 cut frames show no label (already in EVENTS table); conflict logged OPEN.
Sourced: 10 (PICTURE table rows in B037.md). Events 0, gaps 1 (Reference-speed conflict re-verified OPEN). Authority y.

## CTX-CODE-B038 — effective YES (5/5 ok, 0 wrong)
1. spatial.py exists (26 lines) and carries B038 timing formulas at line 18: extra=.30·E(q,.58,1.76), foot=E(q,.25,.55)·(1−E(q,4.15,4.8)), corners=(E(q,5.05,5.56)·(1−E(q,7.1,7.6)),E(q,6.82,7.4)), sweep=E(t,.25,4.15) — OK. Verified glaze/spatial.py:18 verbatim.
2. Camera fixed whole beat: spatial.py:9 ("Beat 35 is the only camera move"), scene.py:17-28 camera() with u=1 settled — yaw 0.86 rad (49.27°), pitch 5°, dist 29.45, f≈4048 — OK. Verified spatial.py:9 and scene.py:14-28 (yaw .86·turn, pitch 61−56, dist 8.5→29.44975, f 1120+2927.93).
3. Walkthrough split in code: speedboat tip z = grid + .78·blend (+extra), houseboat tip z = grid − 1.14·split2, blend=1 during B038; arrows cream underlay w9 + colour w6 (speedboat (153,77,31), houseboat (29,87,76)) — OK. Verified scene.py:127-134 (blend, tips, colours, underlay w9, colour w6).
4. "Its mark stays put": orange dashed foot line + ellipse ring at speedboat tray pin, scene.py:137-141 (colour (169,80,26), ring x±9 y±4 w3); foot on q .25–.55 (cut ~250.9–251.2), off q 4.15–4.8 (cut ~254.8–255.4) — OK. Verified scene.py:163-168 (foot dash + ellipse x±9 y±4 w3, colour (169,80,26)) and spatial.py:18 foot formula; timing consistent with C-pass frames (clear 252.5–255.0, gone 255.5).
5. Right-angle brackets ("perpendicular"): scene.py:142-148 (step .21 along axis + .21 up, colour (19,74,77) w4); corner 0 on q 5.05–5.56 (cut ~255.7–256.2), corner 1 on q 6.82–7.4 (cut ~257.4–258.0) — OK. Verified scene.py:169-173 region (corner ticks) and spatial.py:18 corners formula; timing consistent with C-pass bracket (~256.5, through 258.0).
Sourced: 19. Events 0, gaps 3. Authority y (glaze/ read; live fragment b036-040.json verified 200 in B038.md PICTURE note).

## CTX-CODE-B039 — effective NO (5/5 ok, 0 wrong — sourced count fails the effective test)
1. Camera fixed at end pose of B036 drop, map origin z=2.20977 above grid point gn — OK. Verified flower/flower.py:10-11 (cam=s.camera(1), z=2.20977, origin=s.gn.copy()).
2. Picture cross-fades with reveal=E(t,.28,1.55), scene t 0.28–1.55 = cut 260.42–261.69 — OK. Verified flower.py:25,50 (reveal formula, Image.blend).
3. 11 new rays grow one by one, start=.65+.315·max(0,i−2) s, grow 1.05 s (canoe 0.65–1.70 … cutter 3.80–4.85 scene t) — OK. Verified flower.py:29 (start formula, u=E(t,start,start+1.05)).
4. Arrow style: cream halo (248,231,198,240) w7 under ink core (39,83,91) w4; tip dot r3; origin dot r5 (35,78,73) — OK. Verified flower.py:34-35,49 (halo w7, core w4, tip dot r3, origin dot r5).
5. Name plates: 13 fixed centres in locations{}, NotoSans Regular 32, fill (246,235,210), fade start+0.68→start+1.20 — OK. Verified flower.py:17,19-23,44 (locations{}, plate fill, fade k=E(t,start+.68,start+1.20)) and flower/scene/style.py:4 (namefont Regular 32).
Sourced (reviewer-counted): 2 — only 2 bullets in B039.md carry pass CTX-CODE-B039 (the HADI quote and gaps[7]); the 15-row PICTURE table in B039.md carries NO pass tag, so the 10 claimed items are not attributable in the file. Effective=no under the CODE rule (sourced ≥3 required). Not a quality failure: all 5 claims verified correct. Closer owed: tag the 15 PICTURE table rows with pass CTX-CODE-B039 (do not re-do the pass). Events 0, gaps 0 (gaps[7] already in file, counted in the 2). Authority y (flower/ package read).

## CTX-CODE-B045 — effective YES (5/5 ok, 0 wrong)
1. B045 picture built by workshop/ending.py demonstrate() L78–93: only houseboat arrow moves, three gestures (size amp .52, history amp .52, speed amp .43), each arriving at feature word +0.08 s — OK. Verified ending.py:78-93 (gestures list, amps .52/.52/.43, dt=s(t,launch,tm+.08)).
2. [ size, history, speed ] bracket drawn by strip() L36–47 (NotoSans 30, cream fill (238,231,209,246), rust highlight (149,70,32)) and placed by coords() L48–66 at x=132,y=562, fading in over moves.start−0.04→+0.42 — OK. Verified ending.py:36-47 (strip, pfont 30, fill (238,231,209,246), rust (149,70,32)) and :48-66 (coords x=132,y=562); fade window verified in endframe() (vis=s(t,moves.start−.04,moves.start+.42)).
3. While displaced, arrow shows dashed ghost line (100,117,91) from original tip to new tip, dot at original tip, guide line to houseboat tag, tag restamped teal; green mesh arrow (74,103,29) from raised origin z=2.20977 — OK. Verified ending.py:79,89-92 (dashed (100,117,91), dot, line to locations['houseboat'], mesh_arrow (74,103,29), origin z=2.20977).
4. Ceramic hull image fades out before B045 via endframe() (mix factor 1−s(t, moves.start−0.70, moves.start−0.12)), demonstrate() only runs once t >= T['moves']['start'] — OK. Verified ending.py:115-134 (endframe hull mix, demonstrate gate).
5. Hadi walkthrough step 5 (2026-12-11 13:52) frames B041–B045 as "find another two that are similar which we pick cutter and houseboat…" — OK. Verified HADI_WALKTHROUGH_20261211-1352.md step 5 and B045.md HADI quote (src: hadi-chat 2026-12-11 13:52).
Sourced: 11. Events 0, gaps 0. Authority y (workshop/ending.py read).

## Summary
- CTX-CODE-B036: yes, 5/5, sourced 22, gaps 2, authority y.
- CTX-CODE-B037: yes, 5/5, sourced 10, gaps 1, authority y.
- CTX-CODE-B038: yes, 5/5, sourced 19, gaps 3, authority y.
- CTX-CODE-B039: NO, 5/5, sourced 2 (PICTURE table untagged — closer owed), gaps 0, authority y.
- CTX-CODE-B045: yes, 5/5, sourced 11, gaps 0, authority y.
- json_writes=0 for all five. No playbook defects from these reviews (B039 tagging gap is a worker omission, not a CTX.md error).
- STATS rows appended below (5 rows, reviewer REVIEW-CODE-B036-B039-B045).
