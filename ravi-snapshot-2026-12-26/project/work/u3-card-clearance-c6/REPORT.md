# U3-CARD-CLEARANCE-C6: G11 on GEN C6 clear, no hits in any class

Run Dec 26, 2026 ~05:58-06:05 EST. Classes per SCREENSHOT-TRACE G4 /
U3-CARD-CLEARANCE-C4: A settled pixel overlap while the layout is meant
to be read (only A gets a layout-fix job); B transient fly-over or
landing-bounce overlap (stands for Hadi); C clearance-only, pixels
clear; D other.

## C6 (frames 3462-4084): clear, no hits in any class

GEN dump exists (`unit3-build/dump-gen-c06/`, frames 3432-4084,
nothing unevaluated; blend SHA-256 `fdbc8d35...` equals the dump
header, checked in the probe).

Gate, from PROJ `python3 unit3-build/gate_u3_gen.py --dump-dir unit3-build/dump-gen-c06 --range 3462-4084 --blend unit3-build/Picture-03-GEN-c06.blend --blend unit3-build/assets/u3_props.blend --json work/u3-card-clearance-c6/gate-c06.json`
(log `gate-c06.log`, rc 0): G0/G8/G9/G10/FONT PASS; **G11 PASS**,
12 covers x 24 points, 276 pairs judged, clear, no flags. This
matches the unit-gate PASS already recorded beside the C6 draft.

Per-pair probe (not the gate message), from PROJ `python3 work/u3-card-clearance-c5c6/probe.py c06`
(log `probe-c06.log`, rc 0; re-run `probe-c06-rerun.log` identical modulo the cpulock wait line):
replicates G11 exactly (bbox rects, settled/moving split at
2 px/frame, clear 8 px), enumerates all 276 pairs every frame
3462-4084, GEN and v6.

- GEN: **0 hit pairs -- class A 0, B 0, C 0, D 0.** Worst settled gap
  overall **21.2 px** (`Rim | speedboat` vs `Map pin | hovercraft`,
  f3462, card speed 0.00 px/f) -- the same pair and settled gap as C5.
  No card frame in C6 is moving-class (the cards landed in C4 and
  stay), so there is no fly-over to judge in this chunk.
- v6 same range: 0 hit pairs, worst settled gap 21.0 px
  (`Rim | yacht` vs `Head | yacht`, f3462). GEN is not worse than v6
  anywhere in C6 by this measure.

No class A, so no layout-fix job. No class B or C, so nothing new
stands for Hadi from C6 card clearance; the C4 judgment (19 B + 5 C)
is unchanged and still his.

## Hostile probes (`hostile.log`)

- Absent GEN dump shape (probe copy pointed at chunk c99):
  `REFUSED by name: chunk c99 GEN dump absent: ... card clearance NOT
  proven for c99`, rc 2 -- never a no-subject pass.
- Gate on absent dump dir: `cannot judge: ... dump-gen-c99/gen.json`,
  rc 2.
- Probe with a bogus chunk argument: refused by name, rc 2.
- Truncated gate list read as complete: refused by construction --
  classification comes from the per-pair probe enumerating all 276
  pairs, never the gate message.

## Boundary / named limits

Read-only measurement only: no pins, manifests or delivery files
touched; delivered C5 files frozen and untouched; no Blender. G11
judges card bbox rect vs pin/head points; it does not judge
card-vs-card overlap or leader threads (same boundary as C4/C5).
Heavy steps under `render-slot/cpulock --job U3-CARD-CLEARANCE-C6`;
the probe queued behind sibling rebind work (first run ~4 min wall,
mostly lock queue).

## Evidence

- `gate-c06.log` / `gate-c06.json`: gate run above, rc 0, G11 PASS.
- `probe-c06.log` / `probe-c06-rerun.log`: every pair GEN + v6,
  worst gaps, class counts, re-run identical modulo cpulock line.
- `hostile.log`: absent-dump and bogus-argument refusals by name.
