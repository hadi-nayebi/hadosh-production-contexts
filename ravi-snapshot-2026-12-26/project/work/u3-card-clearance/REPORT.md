# U3-CARD-CLEARANCE (G4): card clearance on GEN scene data

Run Dec 26, 2026 ~02:35 EST. Source gap: `unit3-build/SCREENSHOT-TRACE.md`
G4 (screenshots 10, 26): v6 card clearance had 17 pairs while cards fly in
and land (10 class B transient pixel overlap, 7 class C box/clearance only,
no settled defect); positions change with `map-true-xy`, so G11 must rerun
on GEN. Task decision: the transient overlaps are the open fly-over-heads
motion choice for the draft — class B is shown in the draft and judged by
Hadi there, not fixed blind. Only class A (settled pixel overlap while the
layout is meant to be read) gets a layout fix.

## What GEN data exists, and where the cards are

Boat-name cards (`Rim | <boat>`, 12 boats; `Rim | slip` is not a boat card
and is outside G11's cover list) first draw at f2471 in the v6 reference
(galleon/yacht/runabout f2471, last speedboat f2563, all to f4084).
Chunk C4 is f2189-2948, so every card subject lives in C4-C6, none of
which is built yet. Census (gate's own drawn rule, `gate_u3_gen.Dump.drawn`):

from PROJ `python3 work/u3-card-clearance/census.py` (log `census.log`):
GEN C1 f1-842, C2 f813-1330, C3 f1273-2218 each draw 0 boat cards;
v6 f1-4084 draws 12 boat cards, first f2471, 18,898 boat-card-frames
(22,982 including `Rim | slip`).

## G11 run on every built GEN chunk

from PROJ `python3 unit3-build/gate_u3_gen.py --dump-dir unit3-build/dump-gen --label gen --range 1-842 --blend unit3-build/Picture-03-GEN-c01.blend --blend unit3-build/assets/u3_props.blend --json work/u3-card-clearance/gate-c01.json`
(log `gate-c01.log`, rc 0): G11 PASS, no Rim card drawn in f1-842, no card
subject in this chunk range. Same form for C2 (`dump-gen-c02`, 843-1302,
c02 blend, rc 0) and C3 (`dump-gen-c03`, 1303-2188, c03 blend):
G11 PASS no card subject in both. These are honest no-subject results for
the built ranges, not a clearance pass for the card window.

## The known-bad still fails, and its class

from PROJ `python3 unit3-build/gate_u3_gen.py --selftest`
(log `gate-selftest.log`, SELFTEST PASS 39/39): on the v6 reference dump
G11 FAILs with 12 covers x 24 points, 276 pairs judged; 6 moving-overlap
FAILs, all the hovercraft card at f2551-f2557 (worst Rim | hovercraft vs
Map pin | kayak -24.6 px at f2552), plus 5 moving-clearance flags.
No settled FAIL: every hit is while the card moves. That is class B
(transient fly-over), matching the SCREENSHOT-TRACE classification; the
pair count differs from the trace's 10 B / 7 C because the gate judges
mesh-bbox rects where G11-FRAME-CHECK used silhouette hulls (bbox is
stricter, named in the gate docstring). No class A, so no layout fix.

## Decision recorded

Class B fly-over-heads stands for the draft (task decision): when C4
drafts, the hovercraft card crossing heads/pins around f2551-2557 is
shown as built and Hadi judges the motion there. If he rejects it, the
fix is a card-flight reroute in the C4 spec, declared as an intended
difference — not a clearance-check loosening.

## Named limit / follow-up

GEN clearance for the actual card window cannot run until chunk C4 is
built (cards f2471+; C4 f2189-2948). Registered follow-up
`U3-CARD-CLEARANCE-C4`: rerun G11 on the C4 GEN dump (and C5/C6 as they
build), classify every hit A/B/C/D, class A only gets a layout-fix job.
Until then G11 no-subject PASSes on C1-C3 must not be read as card
clearance proven.

## Flag outside this job (not fixed here)

The C3 gate run (`gate-c03.log`, rc 1) FAILs G9: every drawn boat Shaft
tail reads 0.5000 u off the spec hub and grid origin (limit 0.0001 u),
while G8/G10/G11/FONT pass. U3-GEN-C3 is still running and owns its
unit-gate record; this is flagged for Ravi/C3 review, not touched here
(spec files belong to the running C3 job).

## Hostile shapes

`hostile.log`: census on a missing dump dir and a missing label both
refuse by name (`refused: dump header missing: ...`), never read as
zero cards. Gate selftest covers cards-drawn-without-geometry FAIL by
name and settled-vs-moving split (settled 7 px FAILs even beside a
moving closer approach).
