# CTX-CODE-B036 — report (job-list row 2053, FAST lane, HARD 3-min cap)

- Job: CTX-CODE-B036, beat B036, pass CODE (new family, HQ hq-20261211-1356)
- Start: 14:03:57 EST, end: 14:06 EST (TZ=America/New_York date)
- Authority package (SOURCE_MAP row B036–B038): `glaze/` — read `glaze/scene/scene.py` (188 lines, all), `glaze/scene/style.py`, `glaze/scene/registration.json`, `glaze/spatial.py` (driver). Live fragment NOT re-read this pass: gh.py check failed (direct exec permission denied; python3 run raised a traceback, output truncated) — STABLE from CTX-L-B036 reused, no new live claims. json_writes=0.

## What this pass adds (new vs G2/ASSET)
G2/ASSET already recorded the recipe (fade windows, grid/axes/arrows/tags lines). This CODE pass adds what they did not: (1) `spatial.py` is the real driver and its frame→clock map; (2) the render preamble (`u`/`cam`, canvas blur, book blur); (3) the lifted-lattice rendering (glow, span, wave); (4) `style.py chart()` plaque definition verbatim; (5) registration pins + boat-art sizing/shadow/foot-mark code; (6) walkthrough step 1 checked line-by-line against code — neon lattice CONFIRMED, progressive window blur NOT in code (OPEN gap).

## PICTURE (from code) — written into plans/context/B036.md
- Driver: `glaze/spatial.py:12` clock=1.15+4.90·(q/4.77) over the 4.77 s camera move (i<167); second phase interp knots clock 6.1→14.0 (`spatial.py:17`); vertical Speed-axis overlay fades E(q,3.55,4.7) in spatial.py, not scene.py (`spatial.py:23-24`).
- Camera: `scene.py:82` u=ease(t,1.15,6.05), cam=camera(u); `scene.py:14-30` yaw 0→0.86 rad, pitch 61°→5°, dist 8.5→29.45, f 1120→4047.93, look (−2.92,2.82,1.71); rim dolly keeps rim centred, y≤710.
- Canvas: photo plate blurred σ8 (`scene.py:85`), whole canvas blurred σ5.8 (`scene.py:87`) — CONSTANT, not progressive; book props blur max(.1,2.0·u) (`scene.py:92`), booktop blur max(.4,1.85·u) (`scene.py:108`).
- Board fade-out: (1−ease(t,.3,2.05)) (`scene.py:114`); flat grid (38,95,82) α120·fade, axes (37,87,69) α170·fade (`scene.py:140-143`); Size/History arrows + plaques (`scene.py:144-147`).
- Lift: lift=ease(t,6.88,10.48), height 2.07977·lift (`scene.py:117`); neon lattice glow cyan (111,217,255) α115·lift, span .98+1.45·ease(t,8.2,11.8), travelling light wave (`scene.py:121-139`).
- Speed axis: dashed (16,66,77) α244·lift + 'Speed'/'Reference speed' charts (`scene.py:148-153`).
- Origin arrows: blend .38·ease(6.75,9.9)+.62·ease(9.9,12.55) speedboat / 12.05–13.95 houseboat; tips z +.78 / −1.14; cream 9 px + colour 6 px; tip dot r4 (`scene.py:155-162`).
- Foot marks: dashed drop line + tray ellipse at the speedboat pin (`scene.py:163-168`); corner ticks (19,74,77) w4 (`scene.py:169-173`).
- Boats: 19 views each (`scene.py:78-80`), k=18u, width 157+33u px, shadow ellipse blur 3+tip[2]·1.6 (`scene.py:180-183`); tags label() cream box (`scene.py:65-67`, `scene.py:184`).
- Plaques: `style.py:3-10` chart() — dark plaque (22,54,64), white text (239,249,246), Noto Sans Bold 28, capitalize, radius 4.
- Registration: origin [688,489] px; pins speedboat [762.26,567.23], houseboat [782.80,571.86] (`registration.json`).
- Opening blend: Image.blend(base, im, ease(t,.15,1.35)) for t<1.35 (`scene.py:185`).

## Walkthrough check (Hadi 2026-12-11 13:52, step 1)
- "2d grid … lifts up and becomes like a neon form floating grid space above the table top" — CONFIRMED in code: lift + glowing cyan lattice (`scene.py:117-139`). src: hadi-chat 2026-12-11 13:52.
- "the window gets blurrier so that it shows the focus is on the top of the table" — NOT in code: window/canvas blur is a fixed σ5.8 (`scene.py:87`); only the book props blur grows with u (`scene.py:92,108`). OPEN item in GAPS, never resolved by this pass. src: hadi-chat 2026-12-11 13:52.
- Lift timing: lift starts scene t 6.88 → cut ≈243.7–243.9 (scene t=0 ≈ cut 238.0 anchor), i.e. right at the B036/B037 edge — consistent with walkthrough "Grid lift (B036–B037)".
- Camera settle: u=1 at scene clock 6.05 → cut ≈242.8, vs cut-measured settle 243.1–243.6 (EVENTS) — ~0.3–0.8 s early; within/near frame-measurement tolerance, flagged as an OPEN check, not resolved.

## Gaps closed / opened
- Closed: (1) no PICTURE-from-code section existed for B036 — now written; (2) walkthrough step 1 unchecked against code — now checked (1 confirmed, 1 open).
- Opened (GAPS): progressive window blur missing from code vs Hadi walkthrough; camera-settle ~0.3–0.8 s early vs cut measurement.
- Not closed: live-fragment re-verification via gh.py (script error, see above); P frames still missing (P pass).

## Files actually changed
- plans/context/reports/CTX-CODE-B036.md (this report, written FIRST)
- plans/CTX_JOBLIST.md row 2053 (pending → RUNNING 14:04 → done)
- plans/context/B036.md (`## PICTURE (from code)` section + PASSES line + 2 GAPS items; no other sections touched)

STATS new_items=14 sourced_items=14 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. spatial.py is the driver: first phase clock=1.15+4.90·(q/4.77) over 4.77 s (i<167), second phase interp knots clock 6.1→14.0; vertical Speed-axis overlay fades E(q,3.55,4.7) — src: glaze/spatial.py:12,17,23-24
2. Camera u=ease(t,1.15,6.05), cam=camera(u); yaw 0→0.86 rad, pitch 61°→5°, dist 8.5→29.45, f 1120→4047.93, look (−2.92,2.82,1.71), rim dolly y≤710 — src: glaze/scene/scene.py:82,14-30
3. Window blur is constant σ5.8 in code (scene.py:87), not progressive as Hadi's walkthrough step 1 describes ("window gets blurrier") — OPEN gap — src: glaze/scene/scene.py:85,87,92,108; src: hadi-chat 2026-12-11 13:52
4. Lift is a glowing cyan neon lattice: lift=ease(t,6.88,10.48), height 2.07977·lift, glow (111,217,255) α115·lift, span .98+1.45·ease(t,8.2,11.8), travelling wave — src: glaze/scene/scene.py:117-139; src: hadi-chat 2026-12-11 13:52
5. Axis plaques are style.py chart(): dark plaque (22,54,64), white text (239,249,246), Noto Sans Bold 28, capitalize; registration origin [688,489], pins speedboat [762.26,567.23], houseboat [782.80,571.86] — src: glaze/scene/style.py:3-10; glaze/scene/registration.json
