# Unit 6 storyboard: fresh check v3 (against Hadi 2026-12-13 03:47 3D rules)
Checked: 2026-12-13 ~16:55 EST, row 8534. Source: out/lettered_v2/p01–p21.jpg (1606×903) at normal size + 2× crops P10/P19; balloons vs TRANSCRIPT_LOCKED.md (exact, ≤2/panel, via desc_v3.json). Rules (row 8534): real high-quality 3D geometry, lit shaded tubes + cone heads, no 2D fans/flat planes/shaded areas, local arrows bend near the local origin, 13 arrowheads per local space; cap 79 until every panel clear 3D. v3 renumbers after merging identical raw P14=P15 (panels_v2 md5 6472ffcd both) into one P14; old P16–P21 = new P15–P20. No scene render this run (panels reused; re-renders owed via tools/render_slot.sh one at a time).

| Panel | Beat | Verdict | Evidence |
|---|---|---|---|
| P1 | B057 | OFF | 13-arrow fan reads flat 2D: thin unshaded lines, tiny flat heads, no tube shading, no bend near origin |
| P2 | B057 | OFF | Same flat fan as P1 (chips/labels fine, balloons exact) |
| P3 | B058 | CONFIRMED | Wireframe houseboat is real 3D geometry; fan behind it still thin but picture's subject is clear 3D |
| P4 | B058 | CONFIRMED | Wireframe cutter 3D, as P3 |
| P5 | B058 | OFF | Flat fan only, as P1 |
| P6 | B059 | OFF | Flat fan + flat '?' chips (flat planes) |
| P7 | B059 | OFF | Flat fan only, as P1 |
| P8 | B059.1 | OFF | NEW VISUAL slot strip = flat dark rectangles (flat planes) over flat fan; needs real 3D dials |
| P9 | B060 | OFF | Flat slot strip + flat fan, as P8 (axis words price/carrying/time-on-board correct, purpose not one axis) |
| P10 | B060 | CONFIRMED | Two yellow Staying-aboard arrows (cruise + houseboat, tips match P13 per fresh_check_v2 v2d); shaded shafts/cone heads readable at 2× |
| P11 | B061 | CONFIRMED | Two yellow arrows as P10; haze removed: box x925–950/y105–128 @1280×720 mean RGB 6.8/11.8/17.2 = P10's 6.7/11.9/17.2, no visible patch |
| P12 | B061 | CONFIRMED | Two yellow arrows, as P10 (fresh_check_v2 v2c) |
| P13 | B061 | CONFIRMED | Cruise ship + houseboat pictures, two yellow arrows to each |
| P14 | B062 | CONFIRMED | Merged duplicate: raw p14=p15 shown ONCE, both B062 lines as 2 balloons; shaded tubes, dashed little step readable |
| P15 | B063 | CONFIRMED | Copy step at origin, dashed ghosts; shaded arrows (old P16) |
| P16 | B063 | CONFIRMED | Growing cream copy arrow, same direction (old P17) |
| P17 | B064 | CONFIRMED | House arrow + two stacked yellow heads separated enough to count at 2× (old P18) |
| P18 | B064 | OFF | Stacked yellow heads merged: two shafts fuse, heads overlap at houseboat tip, second head not countable at normal size (old P19); separate them |
| P19 | B065 | OFF | NEW VISUAL cluster = thin flat gold lines, no tube shading/cone heads (old P20) |
| P20 | B065 | OFF | Cluster lines flat as P19 (old P21); average arrow not distinguished by 3D shading |

FRESH v3 TOTAL: 10 CONFIRMED / 10 OFF (20 panels) → visual_gate FAIL, score capped 79 (raw 79.85, consolidation_v3.json). v2's 87.3 predated the 03:47 rules and is superseded.

PROPOSED curiosity (source: P14 merged panel + TRANSCRIPT_LOCKED.md B062; ARC step: houseboat little-step → house direction): when P18's stacked heads are separated in the 3D re-render, give the house-step head a slow pulse on "live on" so the eye lands on the step, not the boatness shaft — test as ALT, default unchanged.
