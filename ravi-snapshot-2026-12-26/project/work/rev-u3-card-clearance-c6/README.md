# REV-U3-CARD-CLEARANCE-C6 — verdict: right way, no must-fix

Reviewed Dec 26, 2026 ~06:10-06:23 EST against the job task, claim_proof
and `work/u3-card-clearance-c6/REPORT.md`. Heavy steps under
`render-slot/cpulock --job REV-U3-CARD-CLEARANCE-C6`; no Blender;
read-only (gate JSON written to this folder, not the builder's).

## Critical list covered

- Derived re-runs identical to builder: gate rc 0, log identical modulo
  the cpulock wait line, `gate-c06.json` byte-identical (G0/G8/G9/G10/
  FONT PASS, G11 PASS 12 covers x 24 points, 276 pairs, clear, flags []);
  probe `c06` rc 0, log identical (GEN 0 hit pairs A0 B0 C0 D0, worst
  settled gap 21.2 px Rim|speedboat vs Map pin|hovercraft f3462 speed
  0.00, no moving frames; v6 0 hits, worst settled 21.0 px).
- Classification from the per-pair probe enumerating all 276 pairs every
  frame 3462-4084, never the gate message. Probe replicates gate G11
  (bbox rects, settled/moving split 2 px/f, clear 8 px, own pin exempt)
  and is stricter: exact 12x24 census, dump covers range, GEN blend
  SHA == dump header, cover unprojectable refuses, pair judged on zero
  frames refuses, non-finite gap refuses.
- Own plants (`plants.py`/`plants.log`, real copies, inode asserted,
  scratch deleted after): honest control copy 0 hits; settled overlap
  planted (Map pin|hovercraft origin := Rim|speedboat origin
  f3500-3510) -> exactly one class A hit, overlap f3500-3510, worst
  settled -21.7 px; NaN pin origin -> refused by name (non-finite gap);
  missing dump -> refused by name (NOT proven). FAILS [].
- Boundary held: live `gen.mw.f32` SHA-256 still equals dump header
  files_sha256 (14ce6ad6...); delivered C5 MP4 SHAs unchanged
  (b31cc73c..., e3131006...); pins/manifests/delivery untouched.
- No class A -> no layout-fix job owed; no B/C -> nothing new for Hadi
  from C6; C4 19B+5C judgment unchanged and still his.

## Archive (2 rows, both dropped, archive_report --check rc 0)

1. Probe skips a frame when the point is unprojectable (project None:
   point within 0.1 u of/behind camera plane) while a cover
   unprojectable refuses. No viewer-visible overlap is hidden (the card
   rect projected, so the card is in front; a point behind the camera
   plane cannot overlap it on screen), and NaN points refuse via the
   non-finite gap. Dropped.
2. Edge contact gap == 0 classes C (clearance-only), and a card's first
   drawn frame counts settled (speed 0). C is still reported to Hadi,
   first-frame-settled only makes classification stricter (toward A);
   C6 worst gap 21.2 px so neither shape occurs live. Dropped.

Named limit stands: G11 judges card bbox rect vs pin/head points, not
card-vs-card overlap or leader threads (same as C4/C5).
