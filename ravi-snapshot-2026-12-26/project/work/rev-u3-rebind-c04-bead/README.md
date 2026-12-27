# REV-U3-REBIND-C04-BEAD: verdict right way, no must-fix

Reviewed Dec 26, 2026 ~07:12-07:20 EST against the job task, claim_proof
and `work/u3-rebind-c04-bead/README.md`. Read-only; heavy re-runs under
`render-slot/cpulock --job REV-U3-REBIND-C04-BEAD`; no Blender.

## Critical list coverage
- Honest binding: verify_final re-run byte-identical to builder log —
  manifest blend + 7 inputs, pin script + 5 inputs, draft-frames PASS,
  every-frame-compare PASS, unit-gate FAIL, classification all bound to
  live blend c7fe8413 and current manifest; dump sealed to live blend
  (gen.json sha256_before == sha256_after == c7fe8413...), frames
  2159-2978, not_evaluated [].
- Compare: derived re-run rc 0, log and proof JSON byte-identical —
  PASS fails 0, frames 2159-2978, judged matrix 641305 / presence
  760960 / colour 657056 / head_geometry 7243 / boat_arrow 7243 /
  leader 1265, camera worst 3.55e-05 px.
- Card classification: classify_pairs re-run (output redirected to this
  folder) identical modulo cpulock wait line and output path; pairs.json
  byte-identical. From structured g11 json + per-pair probe, never the
  gate message: 19 failing + 5 flagged of 276 pairs, 19 class B
  (1-2 frame fly-in overlaps at 66-88 px/frame + bounce apex
  f2583-2584, settled-late gaps 21.2-570.7 px) + 5 class C, class A 0,
  class D 0. Recorded checks: draft-frames PASS, every-frame-compare
  PASS, unit-gate FAIL — never re-recorded PASS. Classification record
  judgment pending-hadi; the 19B+5C judgment is still Hadi's.
- Draft: 254 PNGs, chunk start f_2189 + global step-3 grid
  f_2191..f_2947, all 512x288 (IHDR checked per file).
- Story order (real dump presence, `story-order.log`): no GridZ/spindle
  keys in c04 at all. Leader threads carrack + houseboat present with
  7-8 of 13 Fleet shapes on screen — same state as delivered C4 and the
  fleet-thread keep/drop judgment already Hadi's, not introduced by the
  rebind. Bead: compare bead category absent (judged 0) and picture
  matches v6 with identical judged counts; presence channel nonzero is
  not drawn state (see archive row).
- Delivered C5 frozen: all three SHA-256 unchanged
  (b31cc73c..., e3131006..., bd0e7da9...).
- Boundary: builder evidence untouched by this review (pairs.json and
  gate-classification.json hashes verified before/after).

## Hostile probes (`hostile.log`, pure film_gate functions, scratch copies)
- Live classification record: no problems. Planted class A pair refused
  by name ("only B/C deliver for judgment"); planted judgment
  "approved" refused by name; planted stale blend sha refused by name
  ("belongs to an older draft of this chunk - reclassify").
- Live pin inputs: no problem. Planted stale pin input sha refused by
  name ("edited since it was pinned ... re-pin only by a reviewed job").

## Archive
1 row dropped: builder prose "bead undrawn in c04" vs dump presence
channel nonzero (core pres 770/820, scale >0.01 on 704 chunk frames);
compare bead category judged 0 and picture PASSes vs v6, so the claim
holds for the picture, but presence-channel wording misleads. No a/b/c:
prose nothing reads. Builder's named G11 limit (card bbox vs pin/head
points only) accepted on its evidence, not re-archived.

## Verdict
Right way. Critical list covered, no must-fix. 19B+5C card judgment and
fleet-thread keep/drop remain Hadi's; nothing delivered by this review.
