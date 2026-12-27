# REV-U3-REBIND-C05-BEAD — verdict: right way

Dec 26 2026 ~07:25 EST. No must-fix, no archive rows. Builder evidence
`work/u3-rebind-c05-bead/` untouched; own probe/reruns beside this file.

Critical list covered, own evidence (heavy steps under cpulock):
- Honest binding live: manifest blend == live applied blend 1caac6a2…; all 7
  manifest inputs (incl. u3_props a81f68da, was stale 22a5d50d) and pin script
  31661ee2 + 5 pin inputs SHA-match live; pin pinned_by U3-REBIND-C05-BEAD;
  pin/manifest file SHAs == film-checks pin_sha256/manifest_sha256. Derived
  verify_final.py re-run byte-identical to builder log (verify-rerun.log).
- Photo re-applied and proven live: apply frame 2966, image
  B033-exposure-draft.png, applied blend 1caac6a2 (apply.log); re-expose check
  re-run PASS, 12 pins 0.0000 px, re-runnable at code-done state;
  photo-apply check PASS kind=draft. Own hostile: --kind final FAILs by name
  (record kind/image mismatch, rc 1); builder known-bad pre-apply FAIL by
  name (stale record/manifest/image) stands in knownbad-preapply.log.
- Compare derived re-run identical: PASS fails 0 frames 2919–3491, judged
  matrix 455227 / presence 489342 / colour 470698 / head_geometry 6876 /
  boat_arrow 6876 / leader 1719 / finite 964316 / removed 2, camera worst
  3.553679504659075e-05 px; proof JSON byte-identical to builder's.
- Draft redrawn: 172 PNGs, chunk-start f2949 + global step-3 grid
  2950..3460, all 512×288 IHDR. Film checks draft-frames /
  every-frame-compare / unit-gate (G11 clear) / photo-apply all PASS bound
  to applied blend 1caac6a2 and current manifest.
- Story order from real dump presence 2919–3491: no GridZ/spindle keys;
  bead core/rim drawn 0 frames; leader threads carrack + houseboat drawn
  throughout, Fleet shapes 0→2 (Houseboat from f3246, Speedboat f3274) —
  same state as delivered C5, fleet-thread keep/drop stays Hadi's judgment,
  not introduced by the rebind. Dump header sha before==after==1caac6a2,
  not_evaluated [].
- Delivered C5 frozen: chunk b31cc73c…, joined e3131006…, still bd0e7da9…
  (own sha256, unchanged).
- Hostile: pin_compare WRONG-LABEL refused by name rc 4, pin file SHA
  unchanged before/after (pin-before.sha); stale-blend and pre-bead
  u3_props plants refused by the binding (probe.py ALL PASS).

Limits accepted (builder-named, not archived): composition bad 32
information-only (camera-children class + bead lift rows); wall time
queue-dominated in the single Blender slot, measured; Q4 overlapping
arrows and fleet threads remain Hadi's judgment, unchanged.
