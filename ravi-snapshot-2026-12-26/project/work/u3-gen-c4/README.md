# U3-GEN-C4 evidence (Dec 26 2026)

Chunk c04 frames 2189-2948 built from spec, dumped, compared, pinned, drafted.
Logs beside this file. Numbers reproduce from PROJ
`python3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c04 --gen gen --ref v6 --out work/u3-gen-c4/compare-c04.json`
(log compare-c04.log).

- Leader-rig-ends fill applied before compare, from the reviewed prep proposal
  (work/u3-c4-c6-prep/intended-differences-proposal.json): objects
  [Leader thread | carrack, Leader thread | houseboat, B035 | Copper line],
  span 2541-4084, in unit3-build/spec/intended-differences.json (pre-edit copy
  intended-differences.json.pre beside this file; diff is only that entry).
  emphasis-on-word / exit-shrink-14f / text-face-constraint objects[] left
  empty, as briefed (changes not built). This edit stales c01/c02/c03 compare
  pins' inputs hash: re-pin before any redelivery of those chunks (their
  compares still PASS; leaders undrawn there). U3-REPIN-C01-C02 already
  registered by the C3 review; C3 delivery needs its re-pin too.
- Known-bad probe (probe/ copy of compare + spec, leader-rig-ends objects
  emptied, live spec untouched): compare FAIL 1265 matrix fails, first
  (2541, 'Leader thread | carrack', 'matrix', err 1.329) — exactly the 1265
  leader judgements the fill routes to leader-ends (knownbad.log).
- Dry run 2189-2948 PASS, 1 row skipped (dry-c4.log).
- Build: Picture-03-GEN-c04.blend SHA-256 prefix 1c38fb7f, rc 0
  (build-c04.log); arrows 14 leaders 3; camera max pos err 3.23e-05;
  hide_render bad 0; composition bad 22 = same B033-rig information rows as
  c01/c02/c03.
- Dump: dump-gen-c04/gen.* frames 2159-2978 (chunk ±30), 1651 keys, 1241
  channels, not_evaluated 0, header sha_before == sha_after == blend
  (dump-c04.log, story-census.log). v6.* hardlinked from unit3-build/dump.
- Compare PASS 0 fails frames 2159-2978: matrix 641305, presence 760960,
  colour 657056, head_geometry 7243, boat_arrow 7243, leader 1265, finite
  1347223, removed 2, camera worst 3.55e-05 px.
- Pin: draft/u3/c04/compare.json via pin_compare.py --chunk c04 --write
  (5 traced inputs, honest PASS; pin-c04.log).
- Draft: 254 PNGs step 3 / 40% / samples 1 (draft-c04.log; slot queue behind
  the c03 redraw, 19 busy waits, then drawn). Frames f_2563 and f_2800
  viewed: 12 word cards, arrows from hub, axis words EARLIER/RECENT/SIZE/
  SMALLER, no Z spindle, leader threads only carrack/houseboat/copper.
- Film checks beside draft (draft/u3/c04/film-checks.json): draft-frames
  PASS, every-frame-compare PASS (record-compare.log), unit-gate FAIL
  (record-gate.log) on G11 only: 6 moving-overlap FAILs, no settled hit —
  hovercraft card f2552-2557 (the known class B fly-over, stands for Hadi, no
  layout fix per brief) plus houseboat card f2564-2565 vs canoe/coracle/kayak
  pins and coracle head. G8/G9/G10/FONT PASS (12 boat tails on hub every
  drawn frame). Same gate on the v6 dump (gate-v6-c04.log) also FAILs G11
  with 6 moving overlaps, all hovercraft; the houseboat f2564-2565 overlaps
  do not appear in the v6 run, so classification (class B transient vs GEN
  defect) is owed by U3-CARD-CLEARANCE-C4, which depends on this job. The
  recorded FAIL blocks delivery through film_gate until that classification /
  Hadi's judgment; nothing was hidden or re-recorded to quiet it.
- Story order: no GridZ key in the GEN dump; leader keys are only the 3 kept
  threads (0 boat shapes, 9-12 word labels on their drawn frames per prep
  census); boat-name cards first draw f2471 in this chunk.
- Not delivered to Hadi; assembly/delivery is Ravi's after review and the
  G11 classification.
