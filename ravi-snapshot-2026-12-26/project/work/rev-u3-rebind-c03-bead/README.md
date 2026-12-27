# REV-U3-REBIND-C03-BEAD — verdict: right way

Reviewed U3-REBIND-C03-BEAD (c03 1303-2188 rebind on bead fix) against task,
claim_proof and work/u3-rebind-c03-bead/. No must-fix, no archive rows.

## Critical list covered (own evidence)
- Honest binding live: manifest blend_sha256 b78eda1b == live
  Picture-03-GEN-c03.blend SHA; all 7 manifest inputs fresh incl.
  u3_props a81f68da (was stale 22a5d50d); pin script 31661ee2 + 5 pin
  inputs fresh, pinned_by U3-REBIND-C03-BEAD; dump gen header
  sha256_before==after==b78eda1b, frames [1273,2218], not_evaluated [].
- Derived re-run compare (cpulock): PASS fails 0 frames 1273-2218,
  judged matrix 720054 / presence 805046 / colour 726302 /
  head_geometry+boat_arrow 3124 / camera worst 0.012246 px;
  proof JSON byte-identical to builder's (compare-rerun.log).
- Derived re-run unit-gate (cpulock): G0/G8/G9/G10/G11/FONT OVERALL PASS,
  gate JSON identical to builder's (gate-rerun.log).
- Draft: 296 PNGs, exact step-3 grid 1303..2188, all 512x288;
  draft_core check re-run problems 0 manifest_problems [] (hostile.log).
- Film checks draft-frames/every-frame-compare/unit-gate all PASS bound
  to blend b78eda1b and current manifest sha 4d048513; recorded pin sha
  870f679a == live pin file sha.
- Story order (real dump presence, 1303-2188): no GridZ/spindle keys,
  no Leader keys in c03 dump; Shimmer bead core/rim drawn 0 frames
  (bead geometry judged in c06, as claimed).
- Delivered C5 frozen: chunk b31cc73c, joined e3131006, still bd0e7da9
  unchanged in ~/workspace/your_files/unit3-c5/.

## Hostile
- pin_compare WRONG-LABEL refused by name rc 4, pin sha unchanged
  870f679a before/after (hostile.log).
- Stale-before proof stands: old pin script/inputs + manifest u3_props
  stale by SHA, re-bound only by rebuild/re-pin/redraw, nothing
  hand-edited.

## Limits accepted (builder-named, not archived)
Bead geometry c06 only; joined delivery waits on remaining
rebinds/reviews; wall time queue-dominated (single Blender slot),
measured, not a stall.
