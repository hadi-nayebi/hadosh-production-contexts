# REV-U3-REBIND-C02-BEAD — verdict: right way

Dec 26 2026. Reviewed U3-REBIND-C02-BEAD (c02 843–1302 rebound on the reviewed
bead fix) against its task, claim_proof and evidence in
work/u3-rebind-c02-bead/. No must-fix.

## Critical list covered
- Derived compare re-run under cpulock: from PROJ
  `python3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c02 --gen gen --ref v6 --out work/rev-u3-rebind-c02-bead/compare-rerun.json`
  PASS fails 0 frames 813–1330, judged matrix 398911 / presence 415954 /
  colour 398911 / head_geometry 0 / camera_px 7546 / finite 819060 /
  removed 2, camera worst 0.010525775749990847 px; proof JSON byte-identical
  to the builder's compare-c02.json.
- Derived gate re-run under cpulock: from PROJ
  `python3 unit3-build/gate_u3_gen.py --dump-dir unit3-build/dump-gen-c02 --label gen --range 843-1302 --blend unit3-build/Picture-03-GEN-c02.blend --blend unit3-build/assets/u3_props.blend --json work/rev-u3-rebind-c02-bead/gate-rerun.json`
  OVERALL PASS (G0/G8/G9/G10/G11/FONT), JSON byte-identical to gate-c02.json.
  G9 judging grid origin only is right: head_geometry 0, no boat arrows drawn
  in c02. G11 no Rim card in range.
- Binding probe (probe.py/probe.log, ALL PASS): live blend 253767d9… ==
  manifest blend_sha256 == dump header sha256_before/after; all 7 manifest
  inputs and pin script + 5 pin inputs + 5 ref files SHA-match live files;
  draft-frames / every-frame-compare / unit-gate PASS bound to the new blend
  and current manifest SHA; pin pinned_by U3-REBIND-C02-BEAD.
- Bead undrawn in c02 proven from the dump: Shimmer bead core/rim presence
  count 0 over dump frames 813–1330 (L6d scope-dropped, as claimed).
- Draft: 154 f_*.png on the global step-3 grid (843 + 844,847,…,1300),
  every IHDR 512×288. still_1275.png is the pre-existing 1280×720 still
  (02:20 EST), untouched.
- Delivered C5 frozen: file SHA prefixes b31cc73c / e3131006 / bd0e7da9
  unchanged.
- Own plants on scratch copies (inode asserted different, scratch deleted):
  hand-edited manifest u3_props SHA, stale pin arrows.json SHA, and a
  stale-bound every-frame-compare PASS (old blend) each refused by name.
  Builder's hostile pin (wrong proof-job label, rc 4, nothing written)
  stands in pin-hostile.log; stale-before proof names the pre-rebind
  mismatches, so the rebind was a rebuild/re-pin, never a hand edit.
- Boundary held: read-only review, no Blender, heavy steps under
  render-slot/cpulock --job REV-U3-REBIND-C02-BEAD; nothing delivered.

## Archive (1 row)
Compare on a missing dump dir tracebacks FileNotFoundError (rc 1, no proof
written) instead of refusing by name. Dropped: fails closed, and film_gate
checks the GEN dump header before running the compare, so no consumer
reaches it in the delivery path. repeat_key
"worker_build: fail closed by name".
