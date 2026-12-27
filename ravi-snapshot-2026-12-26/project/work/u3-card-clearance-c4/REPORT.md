# U3-CARD-CLEARANCE-C4: G11 on GEN chunk C4, every hit classified

Run Dec 26, 2026 ~03:10 EST. C4 GEN dump exists
(`unit3-build/dump-gen-c04/`, frames 2159-2978 sealed), so no refusal.
Classes per SCREENSHOT-TRACE G4: A settled pixel overlap while the layout
is meant to be read (only A gets a layout fix); B real but transient
pixel overlap while cards fly in or bounce on landing (stands in the
draft for Hadi to judge); C box/clearance only, pixels clear; D other.

## Gate run (reproduced, identical to builder's record)

from PROJ `python3 unit3-build/gate_u3_gen.py --dump-dir unit3-build/dump-gen-c04 --range 2189-2948 --blend unit3-build/Picture-03-GEN-c04.blend --blend unit3-build/assets/u3_props.blend --json work/u3-card-clearance-c4/gate-c04.json`
(log `gate-c04.log`, rc 1): G8/G9/G10/FONT PASS; G11 FAIL, 12 covers x
24 points, 276 pairs, 5 moving-clearance flags.

**The gate message truncates its failing list to 6 pairs**
(`gate_u3_gen.py`: `failing[:6]`). The builder's "6 moving overlaps, no
settled" and the brief's houseboat-vs-v6 framing both came from that
truncated list. Per-pair probe (`probe.py`/`probe.log`, replicates G11
exactly: bbox rects, settled/moving split at 2 px/frame, clear 8 px)
finds **19 overlap pairs + 5 clearance-only pairs** on GEN C4, and one
pair the gate classes settled. Fix job `U3-GATE-G11-TRUNCATION`
registered: print every failing pair (and the count), known-bad = this
C4 run must list 19.

## Classification (GEN C4, frames 2189-2948)

Class A (settled): **none.** Every overlap is 1-2 frames while the card
flies at 66-88 px/frame or bounces on landing; every pair's settled
layout gap is at least 21 px once the card lands (worst settled gaps in
`probe.log`, mostly 100-465 px).

Class B (transient overlap, 19 pairs), worst gap / frames:
- hovercraft card (first drawn f2543): vs kayak pin -24.6 px f2552,
  longship head -13.5 f2552, longship pin -12.3 f2551-2552, yacht head
  -15.5 f2556, canoe pin -3.0 f2552, kayak head -1.9 f2552, own head
  -0.3 f2557.
- houseboat card (f2553): vs canoe pin -20.0 f2564, kayak pin -12.9
  f2564, coracle pin -9.5 f2565, coracle head -3.5 f2565.
- speedboat card (f2563): vs longship pin -12.2 f2572-2573, trireme
  head -10.1 f2573, longship head -6.1 f2573, hovercraft head -5.2
  f2578, yacht head -4.6 f2577, kayak pin -3.6 f2573, own head -0.7
  f2577, hovercraft pin -2.4 f2583-2584 (landing bounce, below).

The one settled-class hit, `Rim | speedboat` vs `Map pin | hovercraft`
-2.4 px at f2584, is the apex frame of the landing bounce: card rect
187x43 px settled, 197x46 at f2583-2584, gap series f2578-2599 in
`probe.log` (-2.4 at the bounce apex where frame-to-frame speed reads
0, +21.2 px from f2599 on). Class B by the trace definition (bounce on
landing), not a settled layout defect. Draft frame f_2584 viewed: all
12 cards landed and readable, no settled overlap.

Class C (clearance only, gap 0-8 px while moving, 5 pairs = the gate's
5 flags): houseboat card vs canoe head 1.2 px f2564; hovercraft card
vs yacht pin 1.2 f2557, trireme head 0.7 f2552; speedboat card vs
kayak head 5.6 f2573, houseboat head 7.4 f2577.

Class D: none.

## GEN vs v6 (same probe on the v6 subset in dump-gen-c04)

v6: 18 overlap pairs + 5 clearance-only. The houseboat overlaps are
**not new**: v6 has the identical houseboat pin gaps (-20.0/-12.9/-9.5
px, same frames); they were absent from the v6 gate message only
because of the same 6-pair truncation. GEN differences are head
positions moved by map-true-xy: GEN gains hovercraft/yacht-head,
speedboat/trireme-head and speedboat/own-head overlaps, loses
houseboat/canoe-head and houseboat/kayak-head (now clearance-only /
clear). Same class throughout: B/C, no A on either side.

## Decision / delivery consequence

No class A, so no layout-fix job. Class B stands as the open
fly-over-heads motion choice for Hadi to judge in the C4 draft, per
U3-CARD-CLEARANCE. But the recorded unit-gate FAIL blocks delivery
through film_gate, so Ravi/Hadi need the mechanism decided: Hadi cannot
judge the fly-over in a draft the gate will not deliver. Options are a
declared intended difference for class-B pairs or a gate record that
carries the classification; never re-record to quiet it. Flagged to
Ravi, not decided here.

Follow-up `U3-CARD-CLEARANCE-C5C6` registered: rerun G11 on C5/C6 GEN
dumps as they build (cards drawn to f4084), same classification;
refuse by name if a dump is absent.

## Evidence

- `gate-c04.log` / `gate-c04.json`: gate run above, rc 1, G11 FAIL.
- `probe.py` / `probe.log`: every hit pair GEN + v6, overlap/tight
  frames, worst moving/settled gaps, card speeds, landing series.
- Draft frame `draft/u3/c04/f_2584.png` viewed.
