# U4-OCCLUSION-AUDIT: cards/labels/leaders behind boats and grids

Run Dec 26, 2026. Read-only: no Blender, spec, pins or delivery.
Card-card fly-overs are already audited and out of scope; occluders
are boat shapes and grid members. Targets with stored geometry
(boat cards, leader threads) are judged by projected bbox rect;
label and leader-rig targets store no geometry in the dump and are
judged at their origin point only, never as extent proof. Cover is
polygon-true: the occluder bbox corners' convex hull clipped to the
target rect, because a diagonal grid line's bbox rect covers most
of the screen while the line does not. Occlusion needs positive
overlap area and the occluder nearer the camera than the target by
mean corner depth. Every drawn frame of every target is judged, so
named-thing emphasis spans are covered as a subset.

## Known-bad first (`known-bad.log`, KNOWN-BAD PASS)

Plants through classify()+judge() together: card fully covered by a
nearer boat FULL, card in front BEHIND-TARGET, half-covered card
PARTIAL, NaN depth NONFINITE, label origin covered FULL; near-miss
names (brush-jar rim, synonym card, clear-plate card) named, leader
rigs origin-judged, extra grid member and instance-duplicate card
classified and judged. Locked Unit 3 C4 GEN reference through the
same code path: pairs judged 1176, episodes 0, sustained 0 — the
classified cover episodes of that chunk are the reverse direction
(card over points) and this direction is clean.

## Census (Unit 4 dump v3, `run.log`)

Keys 1516 = judged targets+occluders 210 + named unjudged 1306.
Judged: target-card 13, target-leader 2, target-label-origin 91,
target-leader-origin 15, occluder-boat 4, occluder-grid 85.
Named unjudged: near-miss 165 (prop/title/sign/terminal lettering,
clear plates, card/leader/grid-like names incl. EMPTY grid rigs),
other 1141. Pairs judged 9790.

## Result: episodes 14, sustained FULL/PARTIAL targets 0

No card, label origin or leader is ever sustainedly covered by a
boat shape or a grid member. Boat occluders produce no episode at
all. Sustained episodes 3, all TOUCH: a speed-grid line crosses a
card edge for the suspended-plane span at max_cover 0.019 or less
(hovercraft card f611-1801 max_cover 0.012; trireme card f621-1801
max_cover 0.019 and f627-1801 max_cover 0.010). The remaining
episodes are brief opening touches by tray-grid divisions, longest
f1-15 max_cover 0.124, none sustained.

## Decisions for U4-GEN-INPUTS

(1) No occlusion fix needed for boat shapes over cards/labels/
leaders; keep the layout, GEN check re-proves zero sustained
FULL/PARTIAL. (2) Grid lines sit nearer than three card edges in
the source; GEN draws the grid below arrows/heads/cards (shared
grid look), so the touch never paints over the card — declare that
layering in the spec, or move the cards, never leave it to depth
accident. (3) Label extent occlusion is not proven by the dump
(origin only); GEN build judges label rects with its in-frame
check before draft.

## Named limits

Bbox hulls are stricter than silhouettes; mean corner depth orders
whole objects, so interpenetrating assemblies order by their mean;
material alpha beyond object colour not read; clear plates named
unjudged as transparent family; card-card cover out of scope
(already audited); prop/title/sign lettering named near-miss, not
labels.

## Evidence

- `audit.py`; `known-bad.log` (KNOWN-BAD PASS); `run.log` +
  `episodes.csv` (14 rows); `rerun.log` byte-identical log and csv.
- Commands from PROJ: `render-slot/cpulock --job
  U4-OCCLUSION-AUDIT -- nice -n 15 python3
  work/u4-occlusion-audit/audit.py --known-bad` and the same with
  `--u4 --csv work/u4-occlusion-audit/episodes.csv`.
