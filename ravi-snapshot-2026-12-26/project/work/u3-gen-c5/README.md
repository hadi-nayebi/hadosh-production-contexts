# U3-GEN-C5 evidence (Dec 26 2026)

Chunk c05 frames 2949-3461 built from spec, dumped, photo re-exposed and
applied, re-dumped, compared, pinned, drafted. Logs beside this file.
Numbers reproduce from PROJ
`python3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c05 --gen gen --ref v6 --out work/u3-gen-c5/compare-c05.json`
(log compare-c05.log) and from PROJ `python3 work/u3-gen-c5/census.py`
(log story-census.log).

- Dry run 2949-3461 PASS (dry-c5.log).
- Build: Picture-03-GEN-c05.blend pre-apply SHA-256 prefix 4d37ea4b, rc 0
  (build-c05.log, session1.log); camera max pos err 3.23e-05; hide_render
  bad 0; composition bad 22 = same B033-rig information rows as c01-c04.
- Dump 1: dump-gen-c05/gen.* frames 2919-3491 (chunk ±30), 1651 keys, 1241
  channels, not_evaluated 0, header sealed to pre-apply blend
  (dump-c05-1.log). v6.* hardlinked from unit3-build/dump.
- Photo re-expose (capture f2966, derived from shutter-blade motion):
  work/u3-photo-reexpose/B033-exposure-{draft,final}.png + manifest.json
  (reexpose.log, 16 s). Check from PROJ
  `python3 unit3-build/check_photo_reexpose.py --manifest work/u3-photo-reexpose/manifest.json --gen unit3-build/dump-gen-c05/gen --ref unit3-build/dump-gen-c05/v6`
  PASS, 12 pins at 0.0000 px (check-reexpose.log).
- Known-bad before apply: `python3 kit/photo_apply.py check --spec unit3-build/spec/photo.json --kind draft --blend unit3-build/Picture-03-GEN-c05.blend`
  FAIL by name, "the old packed picture may still be showing", rc 1
  (knownbad-preapply.log).
- Apply first attempt REFUSED by name (apply.log first run, session2.log):
  surface 'Photo | Full frame' slot 0 DATA-linked to linked mesh. Real
  shape probed read-only in Blender: object is a library override in the
  shot (library None, override True), mesh linked from u3_props, slot link
  DATA, material linked. Fix in kit/photo_apply.py (pre-edit copies
  photo_apply.py.pre / test_photo_apply.py.pre beside this file): DATA slot
  on an editable object relinks to OBJECT and takes the local material copy;
  mesh and library untouched; relink asserted, refusal kept for
  non-editable objects. Test case updated from refusal to the real shape
  (relink + mesh materials untouched + check PASS): from PROJ
  `python3 kit/test_photo_apply.py` 37 PASS, FAILURES none
  (test-photo-apply.log).
- Apply live: PHOTO-APPLY OK kind=draft frame=2966
  image=B033-exposure-draft.png, record
  unit3-build/Picture-03-GEN-c05.blend.photo-apply.json; applied blend
  SHA-256 prefix 1704572d. Check PASS after apply.
- Re-dump from the applied blend (dump-c05-2.log) so dump header, compare
  pin and draft manifest all bind the applied blend 1704572d; the exposure
  manifest binds the pre-apply blend 4d37ea4b it was rendered from.
- Compare PASS 0 fails frames 2919-3491: matrix 455227, presence 489342,
  colour 470698, head_geometry 6876, boat_arrow 6876, leader 1719, finite
  964316, removed 2, camera worst 3.55e-05 px.
- Pin: draft/u3/c05/compare.json via pin_compare.py --chunk c05 --write
  (5 traced inputs, honest PASS; pin-c05.log).
- Draft: 172 PNGs step 3 / 40% / samples 1 (draft-c05.log). Draft manifest
  blend_sha256 1704572d = applied blend: the delivered draft frames show
  the re-exposed photograph, not the old packed picture. (Ravi saw two
  Blender processes during this job; my sessions ran sequentially under
  blender.lock — build/dump/re-expose, then apply/re-dump, then draft —
  and the draft started 08:46 UTC, after apply at 03:43 EST. The manifest
  binding proves the draft source.)
- Film checks beside draft (draft/u3/c05/film-checks.json): draft-frames
  PASS, every-frame-compare PASS (record-compare.log), unit-gate PASS
  overall incl. G11 clear (record-gate.log), photo-apply PASS
  (record-photo.log).
- Frames viewed: f_3010 print top-left shows the tray map picture (new
  exposure) beside the live tray; f_3397 fleet houseboat/speedboat models
  on screen with 12 word labels and leader threads. No Z spindle either
  frame.
- Story order (story-census.log): no GridZ/spindle key; viewfinder B033
  drawn 2951-2970 (10f before B033 take, audit U3-57, Hadi's call), Flash
  2965-2976, print 2977-3046 after the shutter on "keep that picture";
  kept leaders carrack/houseboat/copper drawn whole chunk.
- FLAGS FOR HADI (not decided here):
  1. Q4 overlapping arrows (~1:48 into Unit 3, this chunk): built as spec
     declares — static overlap shrink canoe/kayak x0.826,
     houseboat/speedboat x0.627 (recommendation A, even shrink). Hadi
     judges from the draft.
  2. Fleet threads: Fleet | Houseboat drawn from f3246, Fleet | Speedboat
     from f3274 (B034 names them), while their leader threads and all 12
     word labels stay. Threads kept as built; keep/drop for 3246-3643 is
     Hadi's judgment.
- Not delivered to Hadi; assembly/delivery is Ravi's after review.
