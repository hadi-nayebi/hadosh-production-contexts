# Unit 12 — image prompts / render specs log

## v1 (UPDF-MATCH-U12V1, row 12820) — written 2026-12-13 07:11 EST, BEFORE any render
No generative image calls. Every panel is a real 3D render in Blender 4.2 (Cycles CPU) from seeded specs
(`v1work/gen_shots_u12.py` → `v1work/shots_u12_v1.json`), scene `v1work/scene_u12_v1.py` (helpers copied from
units/unit-13/v1work/scene_u13_v1.py ← unit-11 ← unit-10 ← unit-05 v4).
Geometry: emissive tube shafts + cone heads, dark void, fog glow (film style of Unit 5 P10–P12). No 2D fans, no flat planes, no shaded areas.
Same word → same short 3D arrow everywhere (seeded by the word), so both "bank" arrows are identical (B099.2).
Threads (attention/borrowing) are tube arcs; thickness = amount lent; never labelled, no numbers.
Cards (2017 paper, link card) and the context window are wireframes of tubes (no plane). Paper title / link title / words are code-placed (Kalam Bold).
No local space is shown in Unit 12 (13-arrow rule does not trigger). Families = bundles of near-parallel arrows from staggered bases; token space and language space = 3D stars with depth (not flat fans).

| Panel | Beat | Shot spec |
|---|---|---|
| P1 | B099 | token space left (dim 3D star of arrows); "bank" lilac arrow right, between river family (teal, top) and money family (amber, bottom), both faint |
| P2 | B099.1 | river sentence over cash sentence, each word with its own 3D arrow |
| P3 | B099.2 | both sentences small; right: each sentence's arrows tip-to-tail with gold total; the two lilac bank segments identical; river total wobbles (two faint ghost totals) |
| P4 | B099.3 | river sentence glowing as a whole; cash sentence dim |
| P5 | B100 | earlier words' arrows brighter, both banks dim; nothing connects |
| P6 | B100.1 | threads from each bank back to every earlier word; river bank turns teal toward a water family, cash bank amber toward a money family |
| P7 | B100.2 | river sentence large; threads from every word to every earlier word; arrows re-pointed |
| P8 | B100.3 | threads from bank: thick from river, hair-thin from "The" |
| P9 | B100.4 | three stacked copies of the sentence receding in depth, threads redrawn on each; bank turns further toward the water family each pass |
| P10 | B101 | ATTENTION lettered once; wireframe paper card, title "Attention Is All You Need"; link card "3.2 Quadrillion Tokens" (callback, not spoken) |
| P11 | B101.1 (1/2) | context window from Unit 11 (wireframe tube box) with many word chains; river sentence glowing inside |
| P12 | B101.1 (2/2) | same window; threads reach back from the newest word across all the lines |
| P13 | B101.2 | river sentence; every thread doubled at uncertain thickness/brightness (flicker, unsure) |
| P14 | B102 | language space glimpse (Unit 9): language directions in five coloured families from one origin, in depth; the river sentence small at the corner |
| P15 | B102.1 | sentence "The river rose over its bank, and flooded the ____" with a gold blank |
| P16 | B102.2 | text chains stream past; each chain's last arrow lights gold (each word is the answer) |
| P17 | B102.3 | the blank pulses; threads from every word lean in as arrows toward it → Unit 13 |

### v1 render revision (07:27 EST, before re-render): own look-check of the first renders — P3 tip-to-tail chains ran off the bottom of the frame (word arrows point down; chain now turned 90° so it runs left→right, every word keeps its own identical arrow, scale 0.75); P4 'glows as a whole' was not visible (added one gold tube underline beneath the river sentence; cash sentence stays dim). Re-render P3, P4.
- P3 second revision (07:34 EST): cash chain total ran past the right edge; chain scale 0.75→0.55.

### v1 fixes after fresh check (07:42 EST, before re-render; fresh_check_v1.md OFF on P3, P9, P13)
- P3: totals drawn as separate gold (#ffcf4a) parallel arrows below each chain (never over the pieces); both lilac bank pieces bold (r 0.036, strength 6); chains start at u 0.64 clear of the word rows.
- P9: the three passes recede in real depth (dz 14 / 7 / 0 → perspective, smaller and fainter at the back), offset up-right; labels on the front copy only; bank turns lilac → lilac-teal → teal pass by pass.
- P13: new 'unsure' thread mode: every pair drawn as two ghost alternatives (bright thick gold low arc vs faint thin blue high arc), both broken into flicker dashes; each word also has a faint ghost second arrow at another angle. Visibly different from P7.
