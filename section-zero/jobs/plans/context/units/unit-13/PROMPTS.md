# Unit 13 — image prompts / render specs log

## v1 (UPDF-MATCH-U13V1, row 12570) — written 2026-12-13 06:40 EST, BEFORE any render
No generative image calls. Every panel is a real 3D render in Blender 4.2 (Cycles CPU) from seeded specs
(`v1work/gen_shots_u13.py` → `v1work/shots_u13_v1.json`, seed 1313), scene `v1work/scene_u13_v1.py`
(helpers copied from units/unit-11/v1work/scene_u11_v1.py ← unit-10 ← unit-05 v4).
Geometry: emissive tube shafts + cone heads, dark void, fog glow (film style of Unit 5 P10–P12). No 2D fans, no flat planes, no shaded areas.
Sphere = Unit 8 concept-sphere look: thousands of small glowing points on the shell only; inside and whole paths hidden (Unit 8 B079.5).
Rings on the surface, attention threads, the pull and the flick are tubes. Ghost pages = wireframe rectangles of tubes with tube text lines (unlabelled texture, no plane, no legible words).
No local space is shown in Unit 13 (so the 13-arrow rule does not trigger); families in P18 are bundles of parallel arrows from staggered bases, not a fan from one origin.
Words: sentence words, candidate names and family names are code-placed (Kalam Bold) at projected 3D positions; balloons by unit-01 lettering.

| Panel | Beat | Shot spec (what the render shows) |
|---|---|---|
| P1 | B103 | river sentence row, each word with its own short 3D arrow; gold blank underline after "the"; faint teal thread bank→river (Unit 12 recall) |
| P2 | B103.1 | same row dimmed; the blank alone pulses bright (no candidates, viewer thinks) |
| P3 | B103.2 | threads from the last word back to every earlier word (thickness = amount lent); long gold arrow from the last word pointing ahead past the blank |
| P4 | B103.3 | camera out: concept sphere of points; small dim sentence in front, its gold ahead-arrow pointing to the sphere; no point yet |
| P5 | B103.4 | sphere from outside; one bright gold point on the surface (the guess) |
| P6 | B103.5 | close to the surface, curved horizon of points, the guess point; no words, no ring |
| P7 | B103.6 | closer: shrinking area as two surface rings (outer faint ghost, inner bright); fields, town, village + 2 dim unnamed points |
| P8 | B103.7 | closeness glow (nearest brightest, thin threads), fields nearest; weighted pick: gold arc + ring lands on town; village still readable |
| P9 | B103.8 (1/2) | bank word arrow with ghost pages around it (everything read); town and village points on the surface |
| P10 | B103.8 (2/2) | more pages stacked toward town than toward village; thin gold pull from bank toward town |
| P11 | B103.9 | hold on the pull (brighter); pages faint; village dimmed |
| P12 | B104 | sentence grows by "town" (gold); threads redraw from the new word; new point on a sphere behind |
| P13 | B104.1 | sentence writing itself (town before dawn); sequence of points on the sphere, newest brightest |
| P14 | B104.2 | training: guess point (gold) vs real word point (white, ring), one amber flick toward the real word; small sentence with re-thickened threads |
| P15 | B104.3 | text streams (unlabelled chains) above the sphere; many guess/real pairs on the surface, gaps tightening |
| P16 | B104.4 | pull-back: the river sentence small in the middle of a sea of text chains (texture) |
| P17 | B104.5 | the whole sphere, dense with points |
| P18 | B104.6 | two bank sentences; river-bank arrow turns into the water family, cash-bank arrow into the money family |

### v1 render note (2026-12-13 ~07:25 EST)
P16 sea of text reduced from 420 to 150 text chains before its final render: 420 chains (~2,000 cone objects) had not finished building after >1 min of CPU on the loaded machine. Same look (unlabelled chains at every depth), fewer chains. Re-rendered as its own call after the batch.
P17 dense sphere: point meshes use icosphere subdivision 1 (instead of 2) for the 6,500-point dense shell only (points are ~6 px at that distance; shape unchanged); first attempt ran >13 min outside the queue and was stopped.
From 07:37 EST every render goes through tools/render_slot.sh (heavy lane, one panel per call), per Ravi's order.

### v1 fixes after fresh check (fresh_check_v1.md, 2026-12-13 07:42 EST) — specs changed BEFORE re-render
- P3: ahead arrow stays at row height, passes the blank and ends near the right frame edge with a full cone head.
- P7: unnamed points ~0.35 strength (dim); outer ghost ring faint (0.35 strength, 30% alpha).
- P8: glow + thread thickness ordered fields > town > village > unnamed (strengths 3.0/1.6/0.75/0.3); threads follow the surface and reach each point; pick = clear amber tube ring around town.
- P10: two pages lean toward village (spaced on the bank→village line), the rest stack toward town; pull thin and dim (0.9). P11: pull brighter (3.0); village point dimmed with its label.
- P12/P13: sequence points larger (0.10, newest 0.16) and spread, newest brightest.
- P15: 14 guess/real pairs, guesses amber vs real words white (as P14), ordered left→right from wide gap to touching; streams kept in a band above the sphere (camera target lowered).
- P10/P11 (07:58): village pages moved to 38% and 58% of the bank→village line so the two-page lean toward village reads separately from the town stack.
### v1 fixes after re-check (2026-12-13 08:25 EST), before re-render
- P8: closeness threads run the full great-circle path to each point (no thread stops short).
- P15: 7 guess/real pairs on one visible arc across the sphere front, gap strictly wide → touching left to right; no scattered pairs. Balloon pad raised to 22 px.
- P16: sentence = "…flooded the town before dawn" as built in P13, one arrow per word, row not compressed.
