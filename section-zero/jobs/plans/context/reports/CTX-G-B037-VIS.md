# CTX-G-B037-VIS — G pass, B037 missing VISUAL bullets

job: CTX-G-B037-VIS · row 2071 · start 14:19:04 EST · end 14:20:27 EST
cap: 3 min. Report written FIRST, then beat-file edit, then row flip.

## Background
CTX-S-B037 claimed 6 VISUAL bullets but only 5 CLAIMS were ever written; the closer
pasted only 1 VISUAL bullet (the whole-sequence summary, B037.md line 31). The 5
bullets below are written here for the first time, from B037.md's own EVENTS table
(CTX-C-B037-FRM, 12 frames 244.04–249.54) and the verified CODE section
(CTX-CODE-B037, scene.py:81–167, spatial.py:8–22). Nothing invented: every cut time
and live status comes from those two sections.

## VISUAL bullets added (to B037.md ## VISUAL, after the existing summary bullet)
1. VISUAL: camera fixed whole beat, no move — cut 244.04–249.82 (frames show the settled low 3/4 view, camera ease already settled before the lift, scene.py:81) and live camera fixed whole beat (STABLE: no camera key inside B037) — src: B037.md ## EVENTS row "Camera fixed" + glaze/scene/scene.py:81 — pass: CTX-G-B037-VIS — maturity: raw
2. VISUAL: flat grid lifts off the tray 245.04–245.54 and reaches full height ~246.04 as a translucent cyan lattice revealed by a travelling light wave (lift=ease(t,6.88,10.48), height 2.07977*lift; wave glow (59,166,231) w6 + core (10,76,103) w3) — LIVE MISSING: grid stays flat on the tray all beat, prims 28–48 never rise (⚠ parity gap) — src: B037.md ## EVENTS rows cut 245.04–246.04 + glaze/scene/scene.py:113,119-138 — pass: CTX-G-B037-VIS — maturity: raw
3. VISUAL: dashed vertical Speed axis already up at 244.04 with origin dot + drop lines, top growing to z+.85+.25*lift; SPEED label (dark text + up arrow, top of axis) fades in 245.54–246.04 — LIVE: axis prim 61 fades in film 258.600→258.900 (delta +0.13, in parity) and label prim 62 fades in film 260.000→260.300 (delta −0.23, in parity); label is a plaque, not handwritten (Hadi 02:27 rule conflict, open) — src: B037.md ## EVENTS rows cut 244.04 / 245.54–246.04 + glaze/scene/scene.py:148-153 — pass: CTX-G-B037-VIS — maturity: raw
4. VISUAL: brown speedboat arrow (origin→boat vector, cream 9 px under brown (153,77,31) 6 px) grows 247.04–248.04 while the chip 3rd slot flips [6,2,0]→[6,2,2] at 247.04–247.54 and [6,2,2]→[6,2,3] at 247.54–248.04; speedboat itself rises above the grid 245.04–245.54 — LIVE MISSING: no brown arrow, chip prim 67 stays [6,2,0] all beat ([6,2,3] only in B038, crossfade 267.315–267.515), speedboat lifts only in B038 (265.515→267.515) — src: B037.md ## EVENTS rows cut 245.04–248.04 + glaze/scene/scene.py:154-162 — pass: CTX-G-B037-VIS — maturity: raw
5. VISUAL: teal SPEED arrow grows down from grid level toward the houseboat 248.04–249.54 while the houseboat drops below the grid plane 249.10–249.54; houseboat floats at grid height at 245.54 — LIVE MISSING: only a thin 3 px axis (prim 61), no teal arrow; houseboat prim 63 stays on the tray all beat — OPEN CONTRADICTION: spatial.py frame() teal overlay alpha is 1−E(lift,.05,.75), i.e. it fades OUT as lift grows, but the cut shows the teal arrow growing 248.04–249.54 (see GAPS) — src: B037.md ## EVENTS rows cut 248.04–249.54 + glaze/spatial.py:16,20-21 — pass: CTX-G-B037-VIS — maturity: raw

## Gaps closed / opened
- Closed: the S-pass VISUAL gap — ## VISUAL now has 1 summary + 5 per-event bullets (6 total), each with cut time + live status + verified src.
- Open (already in GAPS, restated): teal-arrow alpha contradiction (spatial.py:16 vs cut 248.04–249.54); "Reference speed" label absent in cut and live though scene.py:153 draws it; SPEED label plaque vs handwritten rule.

## STATS
STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
1. VISUAL camera fixed whole beat — src: B037.md ## EVENTS row "Camera fixed" + glaze/scene/scene.py:81 — pass: CTX-G-B037-VIS — maturity: raw
2. VISUAL grid lift + light wave 245.04–246.04, live missing — src: B037.md ## EVENTS rows cut 245.04–246.04 + glaze/scene/scene.py:113,119-138 — pass: CTX-G-B037-VIS — maturity: raw
3. VISUAL Speed axis + label, live in parity, plaque conflict open — src: B037.md ## EVENTS rows cut 244.04 / 245.54–246.04 + glaze/scene/scene.py:148-153 — pass: CTX-G-B037-VIS — maturity: raw
4. VISUAL brown arrow + chip 0→2→3 + speedboat rise, live missing — src: B037.md ## EVENTS rows cut 245.04–248.04 + glaze/scene/scene.py:154-162 — pass: CTX-G-B037-VIS — maturity: raw
5. VISUAL teal arrow + houseboat drop, live missing, alpha contradiction open — src: B037.md ## EVENTS rows cut 248.04–249.54 + glaze/spatial.py:16,20-21 — pass: CTX-G-B037-VIS — maturity: raw
