# Unit 8 panels_v2 — fresh independent check (row 21835 UPDF-FIX-U08-3D)

Checkers: three fresh subagents who did not build the panels, 2026-12-13 20:34–20:43 EST.
Criteria: balloons exact vs TRANSCRIPT_LOCKED.md, ≤2/panel, clear space, reading order;
Hadi 03:47 3D rules (lit shaded tubes + cone heads, no 2D fans/flat planes/shaded areas,
local arrows bend near origin, 13 arrowheads/local space); concept sphere real 3D,
≤6 labels, one concept lit per fly-over (STANDARDS.md); surface points, tips hidden,
no multi-origin reveal; silent P13/P16 no balloons.

Round 1: 6 CONFIRMED / 11 OFF (P2/P3 flat fan, P4 extra heads, P6 interior bright,
P8/P11 bend invisible, P10 king map not dim, P12 steps different ways, P15 grey fan,
P16/P17 flat fan). Fixes in panels_v2.py: thicker lit sphere stems + depth falloff,
stronger origin bend, P4 six axes only, P6 interior dimmed, P10 side maps dimmed,
P12 identical plurality step (same seed), P15/P16/P17 shared lean + sphere context.
All 17 re-rendered via tools/render_slot.sh.

## Round 2 (all 17)

| Panel | Beat | Verdict | Reason |
|---|---|---|---|
| P1 | B079.1 | CONFIRMED | Many lit 3D cone-headed arrows radiate in distinct directions; one exact balloon in clear space. |
| P2 | B079.2 | CONFIRMED | Arrow stems converge while their dot ends define the ball/hypersphere; exact balloon clear. |
| P3 | B079.3 | OFF | Tag read before first balloon; tile grid partly hidden behind sphere. |
| P4 | B079.3 | CONFIRMED | Three lit cone-headed axes at one origin with right-angle marker; balloon clear. |
| P5 | B079.4 | CONFIRMED | Arrows reduce to single coloured points over the sphere surface. |
| P6 | B079.5 | OFF | Inward path not faint; bright dot/gold stem, interior maps spiky. |
| P7 | B079.6 | CONFIRMED | Close surface view, point ends only; balloons left-to-right. |
| P8 | B080 | CONFIRMED | Three unlabelled local-map neighbourhoods on dotted surface. |
| P9 | B080.1 | CONFIRMED | One labelled man→woman step lit; no competing labelled map. |
| P10 | B080.1 | CONFIRMED | Brother→sister lit/labelled centre; other maps dim unlabelled. |
| P11 | B082.1 | CONFIRMED | Three white gender steps parallel, same way; one gender tag. |
| P12 | B082.2 | CONFIRMED | Boat→boats and house→houses steps same direction; labels clear. |
| P13 | B082.4 | OFF | Cone arrows float detached from sphere. |
| P14 | B082.5 | CONFIRMED | Bending cone-headed arrows scattered; balloons top then bottom. |
| P15 | B082.6 | CONFIRMED | Coloured arrows lean one way, parallel grey bundle; balloon clear. |
| P16 | B082.7 | CONFIRMED | Silent pullback; clustered arrows + long gold arrow share direction above sphere. |
| P17 | B082.8 | OFF | Grey arrow into balloon; English tag detached; grey arrows compete. |

Round 2 tally: 13 CONFIRMED / 4 OFF. Fixes: P3 slot column clear of sphere + tag
between balloons; P6 path/maps dimmed further; P13 arrows rooted at surface;
P17 other-language arrows far/faint/low, English tag at gold tip. Re-rendered 3,6,13,17.

## Round 3 (redone 4)

| Panel | Beat | Verdict | Reason |
|---|---|---|---|
| P3 | B079.3 | CONFIRMED | Balloons top-first; ≈12,000 tag after first balloon; lit 3D tubes end in surface points, no arrowheads. |
| P6 | B079.5 | CONFIRMED | Balloons clear; surface points; only one faint inward path, interior hidden. |
| P13 | B082.4 | CONFIRMED | Silent, no balloon/labels; lit tube-and-cone arrows rise off point-covered sphere. |
| P17 | B082.8 | CONFIRMED | Balloons left-to-right; shared direction tagged English; faint others neither compete nor touch balloons. |

Final tally: 17/17 CONFIRMED, 0 OFF (rounds 2+3). Max labels/panel 2 (≤6 cap);
fly-over one concept lit (P9 man/woman, P10 brother/sister, king map dim unlabelled).
