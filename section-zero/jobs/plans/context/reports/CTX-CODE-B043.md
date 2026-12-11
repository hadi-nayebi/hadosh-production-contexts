# CTX-CODE-B043 — report (CODE pass, B043, row 2018)

Job: CTX-CODE-B043 · beat B043 · row 2018 · start 13:59:10 EST, end ~14:01 EST
Family: CODE (new, HQ hq-20261211-1356) · fast lane · HARD 3-MIN CAP
Rule: report FIRST, flip row, beat-file edits last. json_writes=0.

## Scripts read (all in ~/workspace/section-zero/assets-intake/)
- workshop/ending.py (full, 145 lines) — AUTHORITY for B043 picture: endframe/coords/strip/demonstrate/corner. Read y.
- workshop/beat41.py + pair/beat41.py (identical copies, same docstring/lines) — houseboat art / tabletop(). Read y.
- computer/reveal.py L7, computer/fleet.py L6, computer/purpose_return.py L97/126/139/150/203/207, computer/render.py L76/114/116/186/202, computer/notes.py L20/22/41/64 — grep for cutter/043. These are the B048+ computer-void fleet, NOT the B043 picture. Read y (grep).
- computer/Direction-section-transcript.txt L19, L51, L53 — "age" wording. Read y.
- glaze/scene.py, flower.py, workshop/entry.py, computer/void_scene.py, computer/local_surface.py, computer/home_space.py, computer/concept_map.py — grep for cutter/043: no B043 hits (glaze=B036–38, flower=B039+, void/entry/home_space=B046+). Not B043 sources.
- plans/context/HADI_WALKTHROUGH_20261211-1352.md step 5 (mandatory, HQ hq-20261211-1356). Read y.
- workshop/AGENTS.md (house rules, read on runtime prompt). Read y.

## Picture claims (from code) — every line cited file:line
1. Base picture is the 13-ray flower still `selected=flower(1068)`, crossfaded from `tail_still=flower(824)` at the pair start — src: workshop/ending.py L10-11, L119-121 — pass: CTX-CODE-B043 — maturity: raw
2. Camera is STATIC in B043: endframe() applies no warp/camera() call; the frame is the flower still plus overlays — src: workshop/ending.py L115-135 — pass: CTX-CODE-B043 — maturity: raw
3. Houseboat/cutter trace highlights fire at each name +1.07 s (age window −0.12..1.07) — src: workshop/ending.py L122-124 — pass: CTX-CODE-B043 — maturity: raw
4. Strip "[ size, history, speed ]" is a PIL plate: 49 px tall, NotoSans 30 px, cream fill (238,231,209,246), outline (154,145,118), at x=132, y=562 on 1280×720; neutral word (58,65,57), highlighted word rust (149,70,32) — src: workshop/ending.py L36-46, L49 — pass: CTX-CODE-B043 — maturity: raw
5. Strip fades in at word('cutter','size')−0.46→−0.05 and out before the B044 'home' line (T['home'].start−0.53→−0.05); each spoken word highlights tm−0.12→tm+0.11 rise, holds, falls tm+0.28→tm+0.69, for line_ids 'cutter' AND 'moves' — src: workshop/ending.py L52-57, L131-133 — pass: CTX-CODE-B043 — maturity: raw
6. The ceramic hull / tabletop() houseboat does NOT appear in B043: it only mixes in during T['home'].start−0.2 < t < T['moves'].start (the B044 home window) — src: workshop/ending.py L124-128; workshop/beat41.py L78-95 — pass: CTX-CODE-B043 — maturity: raw
7. demonstrate() (houseboat-vector arrow moves) and corner() (axes reappearing) do NOT run in B043: demonstrate only when t ≥ T['moves'].start (B045+), corner only during perpendicular→entry_start (B046+) — src: workshop/ending.py L78-93, L94-113, L130, L134 — pass: CTX-CODE-B043 — maturity: raw
8. Walkthrough step 5 matches: "find another two that are similar which we pick cutter and houseboat and then we start to argue with their similarities" — src: hadi-chat 2026-12-11 13:52 (HADI_WALKTHROUGH_20261211-1352.md step 5) — pass: CTX-CODE-B043 — maturity: raw

## Gaps closed (2)
- Strip timing/position/colours now from code, not just cut frames: closes the "strip appear/highlight timing" part of plan_ready missing list (still needs 0.5 s C frame confirmation by eye).
- Ceramic hull NOT in B043 (was ambiguous in B043.md visual[5]/open_questions): hull is a B044 event only.

## OPEN conflicts (logged, never resolved)
1. OPEN: computer/Direction-section-transcript.txt L19 says the pair "came close on size, age, and speed" — B043 narration (review/spec.json beats.43) says "history", not "age". Wording conflict between the later computer-section transcript and the B043 line; needs Hadi/PLAN decision.
2. OPEN: workshop/beat41.py and pair/beat41.py are byte-identical duplicates (same docstring, same lines); ending.py imports `from beat41 import tabletop` (workshop copy) while SOURCE_MAP names pair/beat41.py. Which copy is authoritative if they drift? Needs a ruling, not a guess.
3. No conflict with the walkthrough: step 5 matches the cut/transcript for B041–B045.

## Files changed
- This report: plans/context/reports/CTX-CODE-B043.md
- Row 2018 flipped to done (after report).
- plans/context/B043.md: ## PICTURE (from code) section added (after row flip).

STATS new_items=8 sourced_items=8 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Base picture is flower(1068) 'selected', crossfaded from flower(824) — src: workshop/ending.py L10-11, L119-121
2. Camera static in B043, no warp in endframe() — src: workshop/ending.py L115-135
3. Strip plate 49 px, NotoSans 30, cream (238,231,209), at x=132 y=562; neutral (58,65,57), highlight rust (149,70,32) — src: workshop/ending.py L36-46, L49
4. Strip fade-in word('cutter','size')−0.46→−0.05, fade-out before 'home' −0.53→−0.05; word highlight tm−0.12→+0.11 rise, fall +0.28→+0.69 — src: workshop/ending.py L52-57, L131-133
5. Ceramic hull/tabletop() only in the B044 home window, not B043 — src: workshop/ending.py L124-128; workshop/beat41.py L78-95
