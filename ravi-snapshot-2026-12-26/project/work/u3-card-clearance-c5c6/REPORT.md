# U3-CARD-CLEARANCE-C5C6: G11 on GEN C5 classified; C6 refused by name

Run Dec 26, 2026 ~04:20-04:35 EST. Classes per SCREENSHOT-TRACE G4 /
U3-CARD-CLEARANCE-C4: A settled pixel overlap while the layout is meant
to be read (only A gets a layout-fix job); B transient fly-over or
landing-bounce overlap (stands for Hadi); C clearance-only, pixels
clear; D other.

## C5 (frames 2949-3461): clear, no hits in any class

GEN dump exists (`unit3-build/dump-gen-c05/`, frames 2919-3491,
depsgraph, nothing unevaluated; blend SHA-256 `1704572d...` equals the
dump header, checked in the probe).

Gate, from PROJ `python3 unit3-build/gate_u3_gen.py --dump-dir unit3-build/dump-gen-c05 --range 2949-3461 --blend unit3-build/Picture-03-GEN-c05.blend --blend unit3-build/assets/u3_props.blend --json work/u3-card-clearance-c5c6/gate-c05.json`
(log `gate-c05.log`, rc 0): G0/G8/G9/G10/FONT PASS; **G11 PASS**,
12 covers x 24 points, 276 pairs judged, clear, no flags.

Per-pair probe (not the gate message, which truncates its failing
list -- U3-GATE-G11-TRUNCATION), from PROJ `python3 work/u3-card-clearance-c5c6/probe.py c05`
(log `probe-c05.log`, rc 0): replicates G11 exactly (bbox rects,
settled/moving split at 2 px/frame, clear 8 px), enumerates all
276 pairs every frame 2949-3461, GEN and v6.

- GEN: **0 hit pairs -- class A 0, B 0, C 0, D 0.** Worst settled gap
  overall **21.2 px** (`Rim | speedboat` vs `Map pin | hovercraft`,
  f2949, card speed 0.00 px/f) -- the same pair that was the C4
  landing-bounce hit, now settled clear, matching the C4 probe's
  +21.2 px settled series. No card frame in C5 is moving-class
  (every card centre speed <= 2 px/frame; the cards landed in C4 and
  stay), so there is no fly-over to judge in this chunk.
- v6 same range: 0 hit pairs, worst settled gap 21.0 px
  (`Rim | yacht` vs `Head | yacht`, f2949). GEN is not worse than v6
  anywhere in C5 by this measure.

No class A, so no layout-fix job. No class B, so nothing new stands
for Hadi from C5 card clearance.

## C6 (frames 3462-4084): REFUSED by name, not proven

The C6 GEN dump does not exist yet (U3-GEN-C6 not built;
`unit3-build/dump-gen-c06/` absent). Per the brief, this is a refusal,
never a no-subject pass (`hostile.log`):

- from PROJ `python3 work/u3-card-clearance-c5c6/probe.py c06` ->
  `REFUSED by name: chunk c06 GEN dump absent: .../unit3-build/dump-gen-c06 does not exist; card clearance NOT proven for c06`, rc 2.
- Gate on the same absent dump -> `cannot judge: [Errno 2] No such
  file or directory: 'unit3-build/dump-gen-c06/gen.json'`, rc 2.

Follow-up `U3-CARD-CLEARANCE-C6` registered (depends on U3-GEN-C6):
same gate + per-pair probe + A/B/C/D classification on the C6 GEN dump
once it builds; only class A gets a named layout-fix job. Cards are
drawn to f4084, so C6 clearance remains owed until that job runs --
this report does not claim it.

## Boundary / named limits

Read-only measurement only: no pins hand-edited, no checks re-recorded,
nothing in `draft/u3/c05/` touched (U3-COMPARE-EPISODE-AXIS re-pinning
and DAILY-U3-C5 assembly were running beside this job). G11 judges
card bbox rect vs pin/head points; it does not judge card-vs-card
overlap or leader threads (same boundary as C4).

## Evidence

- `gate-c05.log` / `gate-c05.json`: gate run above, rc 0, G11 PASS.
- `probe.py` / `probe-c05.log`: every pair GEN + v6, worst gaps,
  class counts.
- `hostile.log`: C6 probe + gate refusals by name, rc 2 both.
