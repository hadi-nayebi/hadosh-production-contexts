# CTX-CODE-B041 — report (CODE pass, B041, row 2016)

Start 13:59:09 EST, report written 14:00 EST. HARD 3-MIN CAP. OBSERVE only; json_writes=0.

## Scripts read (assets-intake, paths relative to it)

- flower/pair.py (16 lines) — the B041 authority: `find_pair(t)` pair-highlight render + `export(39, 273, ...)` — READ, cited below.
- flower/flower.py (65 lines) — `image38(t, focus)` builds the settled 13-ray flower `pair.py` blends from — READ.
- flower/scene/scene.py — `ease` L11, `camera(t)` L14–30, `project` L31, `ground` L33, `arrow` L68, `render` L81 — READ (camera + projection only).
- flower/README.md — beats 38–39, vessels.json, 2.20° pair, search pause — READ.
- flower/vessels.json — houseboat pin L72–75, cutter pin L86–89 — READ (pins only).
- pair/beat41.json (1 line) + pair/visual41.json (27 lines) — READ; both belong to ChatGPT beat 41 = OUR B044, not B041 (see OPEN conflict).
- computer/Direction-from-boat-to-house.pdf + computer/Direction-section-transcript.txt — NOT read (cap); gap left open.
- HADI_WALKTHROUGH_20261211-1352.md step 5 — READ, quoted below.

## PICTURE (from code) — claims with file:line cites

1. The settled picture is 13 arrows from one origin: `flower.py` L13 names 13 vessels; origin `z=2.20977` (flower.py L8); arrows drawn `s.arrow(d,a,b,...)` (flower.py L36) from projected origin `a=P(origin)` (L27).
2. Camera is a fixed low-angle 3D camera at t=1: `cam=s.camera(1)` (flower.py L8); `camera(t)` L14–17: yaw `0.86*t`, dist `8.5+(29.44975-8.5)*(0.28*t+0.72*t)`, pitch `61-56*t` degrees, focal `1120+2927.93*(0.22*t+0.78*t)`; 1280x720, 30 fps (flower.py `export` L57).
3. Colours: arrow underlay cream `(248,231,198,240)` width 7, colour width 4 (6 when selected) (flower.py L36–37); selected cutter/houseboat green `(32,95,77)`, speedboat orange `(147,70,31)` while reveal<1, others ink `(39,83,91)` (flower.py L16, L35); origin dot `(35,78,73)` r=5 (flower.py L52).
4. Name plates: rounded rect radius 5; active fill `(25,77,76)` text `(252,247,231)`, inactive fill `(246,235,210)` text `(39,59,51)`, outline `(91,95,78)` (flower.py L20–25); plates sit at fixed screen `locations` (flower.py L17), e.g. houseboat `(371,478)`, cutter `(583,494)`; leader line width 2 (flower.py L43).
5. Pair highlight (the B041 event): `pair.py` L3–4 `focus=E(t,5.85,6.70)` blends whole→selected; tip rings at houseboat from 6.2 s, cutter from 7.35 s (pair.py L6), each ring radius `4+7*alpha`, outline `(255,231,151)` width 3, alpha envelope `k*(1-E(t,start+.62,start+1.06))` (pair.py L7–11). Voice: `39-search.wav` at 0 s, `39-pair.wav` at 5.65 s (pair.py L16).
6. Timing in the code's own clock (273 frames @30 fps = 9.1 s, pair.py L16): reveal `E(t,.28,1.55)` (flower.py L26); arrows grow from `.65+.315*max(0,i-2)` (flower.py L29); names fade in from `+.68` (flower.py L48). NOTE: this clock is ChatGPT's render clock, not the cut clock (B041 cut 267.66–270.24); mapping code-t → cut-t is a gap.
7. Geometry: houseboat pin `[782.8, 571.9]`, cutter pin `[789, 569]` (vessels.json L72–89); "differ by about 2.20 degrees in 3D, closer than any other pair" (flower/README.md L3); speed offsets are "illustrative… teaching values" (README.md L3).
8. Hadi walkthrough step 5 (src: hadi-chat 2026-12-11 13:52): "find another two that are similar which we pick cutter and houseboat and then we start to argue with their similarities as based on the transcript". Code matches: the pair highlight picks exactly cutter + houseboat, no other pair.

## Gaps closed

- gaps[3] (flower/pair.py, pair/visual41.json, pair/beat41.json not read) — CLOSED: all three read; pair.py is the B041 authority.
- open_questions[2] (ChatGPT numbering: flower 'beat 39' / pair 'Beats 40-41' map to which of our ids?) — PARTLY CLOSED: flower export 39 = our B041+B042 speech (39-search + 39-pair); pair/beat41.json = our B044, not B041 (see OPEN conflict).

## OPEN conflicts (logged, never resolved)

- OPEN-1: pair/beat41.json narration is "The houseboat. It's designed to be a home. Which of our three numbers tells you that?" — that is OUR B044 (purpose question), not our B041 ("Which two arrows still point almost the same way?"). ChatGPT's pair/beat41 + visual41.json (window_light_seconds [2.37, 2.82], match_dissolve [4.72, 5.44], glass_camera_settles 7.02) describe B044, not B041. Do not use visual41.json timings for B041.
- OPEN-2: code clock vs cut clock: pair.py ring times (houseboat 6.2 s, cutter 7.35 s) sit on ChatGPT's 9.1 s render clock; B041 cut range is 267.66–270.24 (2.58 s). The ring sequence cannot be pasted onto the cut without a measured code-t → cut-t map — gap for a C pass.
- OPEN-3 (carried): computer/Direction-from-boat-to-house.pdf + Direction-section-transcript.txt not read in this cap; the walkthrough says "you already have my documents for all these beats ... the google doc" — a CODE2 pass should read them.

## Files changed

- This report: plans/context/reports/CTX-CODE-B041.md
- plans/context/B041.md — ## PICTURE (from code) section added (after row flip)
- Row 2016 flipped to done (after report)

STATS new_items=8 sourced_items=8 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Settled picture is 13 arrows from one origin at z=2.20977 — src: flower/flower.py L8, L13, L27, L36
2. Camera fixed low-angle 3D at t=1, 1280x720 30fps — src: flower/flower.py L8, L57; flower/scene/scene.py L14-17
3. Pair highlight: tip rings houseboat 6.2s / cutter 7.35s, radius 4+7*alpha, outline (255,231,151) w3 — src: flower/pair.py L3-11
4. Name plates rounded rect r5, active teal fill / inactive cream fill — src: flower/flower.py L20-25
5. Houseboat/cutter differ ~2.20 deg in 3D, closest pair; speed offsets are teaching values — src: flower/README.md L3; flower/vessels.json L72-89
