# REV-U3-REBIND-C01-BEAD — verdict right way, no must-fix

Dec 26 2026. Reviewed U3-REBIND-C01-BEAD vs task/claim_proof/evidence
work/u3-rebind-c01-bead/.

Critical list covered:
- Derived re-run under cpulock identical: from PROJ
  `python3 work/u3-rebind-c01-bead/verify.py` ALL OK (281 frames, manifest
  fresh incl. u3_props a81f68da, pin fresh script+5 inputs pinned_by this job,
  3 film checks PASS bound to manifest 91bfcf2a/blend 22324788, dump header
  binds rebuilt blend frames 1-842 nothing unevaluated, bead rim/core drawn
  0, delivered C5 SHAs b31cc73c/e3131006/bd0e7da9 unchanged, hostile copies
  stale by name).
- Own probe (probe.py, PROBE PASS): draft exactly 281 PNGs on step-3 grid
  1..841, every IHDR 512x288; story order on real dump presence: no GridZ,
  no spindle, no Leader keys in c01, bead core/rim 0 drawn frames; manifest
  blend == live blend == dump header before/after, all 7 manifest inputs,
  pin script + 5 inputs + 5 ref files SHA-match live; all 3 film checks
  PASS bound to current manifest+blend; plants: stale-bound compare PASS
  and hand-edited (pre-rebind) blend sha mismatch by binding, gen!=ref.
- Compare re-run under cpulock to scratch: PASS fails 0 frames 1-842,
  judged matrix 634381 / presence 820950 / colour 634555 / head_geometry
  174 / camera_px 10592 / finite 1300791 / removed 2, camera worst
  0.027775313607786005 px; proof JSON byte-identical to builder's.
- Gate re-run under cpulock to scratch: OVERALL PASS G0/G8/G9/G10/G11/FONT,
  JSON byte-identical to builder's gate-c01.json.
- Boundary held: read-only, no Blender, delivered C5 untouched, no
  manifest/pin hand-edited (pin written by pin_compare --chunk c01,
  pinned_by this job; manifest by render_chunk).

Archive: none. Composition bad 22 is the builder-named known B033/Flash
camera-children class (information only, compare is film judge) — accepted
named limit, not re-archived.
