# REV-U6-GEN-C1 — independent review, Unit 6 GEN C1 (GEN 1-702)

Reviewer, Dec 26 2026 evening EST. Code-only; no blender.lock taken, no
spec/kit/deliverable edited. Evidence judged directly: draft/still files,
GEN dump `unit6-build/dump-gen/gen` (562 keys, 1-702), reference dump
`unit6-build/dump/v5g` (617 keys), `unit6-build/spec/`, wrapper
`work/u6-gen-c1/build_asis_u6.py`, builder logs in `work/u6-gen-c1/`.

## Verdict: SHORTCUT as a finished chunk; FIT to send Hadi as-is with the fault list

Must-fixes exist (below), so this is not a right-way finished/deliverable
chunk and must not go through `film_gate deliver` or be called locked.
Under Hadi's Dec 26 as-is loop (build current state, skip+list faults, never
hold video for reviews/gates) the draft IS fit to send now, chunk alone as
labelled, with the skip/fault list. The picture is coherent (still f359
inspected: fleet fan, kit heads/shafts, pin/nucleus dots, local grid,
SIZE/AGE/SPEED drums, houseboat/cutter drawings+labels; no house, leaders
or LANGUAGE MODELS sign).

## Verified claims (reviewer's own checks)

- Draft: ffprobe 702 frames read, 512x288, 30 fps, 23.400 s, h264 + AAC
  48 kHz stereo 23.400 s, 1,342,472 bytes, sha256
  66f254da2428b8fda4f33ae36b7ff1cbb6519b249abfb8300d4e6e113be992b5
  (matches assemble.log). 234 draft PNGs f_0001..f_0700 step 3 in
  draft/u6/c01, manifest percent 40 / step 3 / samples 1, blend sha pinned;
  assemble-work holds the 702 held frames; no blackdetect hits (0.5 s).
  Audio trimmed 0-23.4 s from unit6-build/audio/u6-gen.wav (2323 f mix).
- Still: Unit-06-C1-still-f0359.png 1280x720 RGBA, sha256
  d3ae8d324fa78a06f30ee9b8c50f9874daaa3359203e6278821ae62559266bfd.
- Blend sha256 1dffa74e290d9bf9bc4f8539c8a66c2eeddce21d08a0eba83701577b793abcb8
  matches summary.log, dump header sha256_before/after and draft manifest.
- Compare: recount of compare.log = 173 FAIL entries, colour 58 / matrix 40
  / presence-mismatch 54 / drawn-in-ref-not-in-gen 16 /
  drawn-in-gen-not-in-ref 5; camera vs rig.mf9 worst 6.13e-07 PASS
  (compare-proof.json binds gen/ref blend+dump header SHAs, retime-mapped
  ref frames 1-674). Builder numbers accurate.
- Wrapper skips: build-dump6.log shows exactly 3 ASIS skips (camera verify,
  verify_hide, verify_layer), layers L0-L7 all ran unguarded and ok,
  composition bad 0 missing 0, facing 9 labels worst 5.39e-04 rad.
  Wrapper guards only BU.verify_pencil/dash/hide/fades/facing,
  AL.verify_layer and X.assert_camera_matrix. Caveat: verify_* wrappers
  catch Exception, not only AssertionError — broader than "only failing
  verify asserts"; in this run all three skips were AssertionErrors.
- Story order PASS, independently re-derived from GEN dump drawn census
  (presence + world scale > 1e-3): no drawn key matching ^house(?!boat),
  leader, LANGUAGE MODELS/Models |, ^Home or ^House in C1; drawn grid keys
  are the 5 Origin grid local-1 keys, z_axis true with reason in sets.json
  (Z introduced Unit 4). Busiest frame 359 (189 drawn) matches story.log.
- Chunk-alone note (CHUNK-NOTES.md) is accurate: chunk alone, join later,
  skips/compare FAIL/screen-floors/film_gate gaps all disclosed. It omits
  the selftest FAIL 23/26 detail (3 failing checks named in build-dump6.log:
  camera rig vs rail, hide_render listing, owner resolution).

## MUST-FIX findings (triage a = Hadi sees it wrong, b = breaks his rule,
## c = feeds wrong data/verdict downstream)

1. (a,c) Houseboat arrow alpha 0.86 vs reference 1.0, Head|Shaft houseboat,
   all 702 frames (compare colour worst 0.1400). Spec anim.json channels
   1440/1441 key alpha 0.86 sourced "v5g eval (refit) U6-ARROWS", but the
   v5g Head|Shaft houseboat alpha is 1.0; no intended-difference declares
   it. One systematically translucent arrow. Owner: U6-ARROWS alpha refit
   fix in spec/anim.json (new job, e.g. U6-C1-HOUSEBOAT-ALPHA), redraw C1.
2. (c) Compare declarations missing in consumer vocabulary — the bulk of
   the 173. Intended in prose (MF1/MF2/MF3/MF11/MF12, arrows.json rules,
   sets.json grid) but compare_u6.py honours only removed/gen_only/
   rotation/scale+color.alpha/grid-name/camera entries, and none cover:
   Head|*/Shaft|* matrix (26, kit unit-geometry basis; shaft origin = hub
   exactly, head origin within 0.002-0.003 u retime-mapped, so picture is
   the intended kit arrow, judge is missing), Pin|*/Nucleus|* presence
   (26; GEN scale 1 vs ref scale <1e-3, same colour, pin translation diff
   <=1.03e-05), Mean/Step/House heads+shaft ref-only vs Head|mean/
   Shaft|mean gen-only (house/step drawn_runs start GEN 1892/1421, ref
   alpha 0 in C1 — story-correct absence, undeclared), Origin grid + z
   rulers gen-only (compare is_grid patterns miss "Origin grid | ..."),
   and #2 duplicate keys (Follow/ID/Role #2 matrix/colour; base declared
   MF5/MF10, duplicates identical to base on both sides, undeclared).
   Fix shape per REV-U6-AXIS-DASH lessons: declarations compare actually
   routes, judged by presence/alpha>0/tip-hub geometry, never a blind
   exemption; absent/undrawn/alpha-0 plants must FAIL. Owner: new job
   U6-COMPARE-DECLARATIONS (compare_u6.py + intended-differences.json).
   Until then compare FAIL blocks film_gate delivery — correctly.
3. (c) Screen floors cannot judge (rc 2): unclassified names include real
   heads Head|* (28), Arc|*, Mean shaft edge, grid z rulers, and
   Home/boat detail/gold/line/rim (+#2). HEAD_PATTERNS has no ^Head \| ,
   LINE_PATTERNS already covers Shaft|/Axis dash|. Head/line floors in C1
   are therefore unproven. Blocks formal delivery; travels beside the
   as-is draft. Owner: new job U6-SCREEN-FLOORS-CLASSIFY — classify
   Head| as head, Arc|/Mean edge/z rulers as line or EXCLUDED with
   reason, Home/boat drawing parts EXCLUDED with reason, then run
   every-frame census on GEN dump 1-702 and record beside the draft.
4. (c) film_gate not run: no draft/u6/chunks.json, no draft/u6/compare.json
   pin (verified absent; draft/u3,u4 have tables). Blocks record/deliver,
   not the as-is send. Owner: new job U6-FILM-GATE-TABLE — chunk table
   (GEN 2323 basis) + compare pin (compare_u6.py + SHA, dump folders),
   then record draft-frames / every-frame-compare / screen-floors.
5. (c) Builder-verify skips are declaration/check gaps that will recur in
   C2-C4: verify_hide partition omits kit-built Arc|*/Axis dash|axis-0/
   Glow run|house mean (their C1 visibility is correct per gen_only spans:
   Arc/Glow undrawn, Axis dash drawn 340-699); camera verify 9 frames
   f1327-1406 worst 1.837e-03 rad, 0 in C1, while compare vs rig.mf9
   PASSes — builder expectation and mf9 path disagree, resolve before C3;
   arrows verify at f2323 only: 23 shaft radial scales non-uniform by
   ~0.04% (invisible) and house mean head off plan 0.0175 u at a frame
   outside its drawn run (1892-2250) — measure in-span before its chunk.
   Owners: U6-HIDE-PARTITION, U6-CAM-VERIFY-MF9, U6-ARROW-VERIFY-SPAN
   (new jobs; none live in register at review).
6. (c) story_check.py PASS is weaker than claimed: it reports "removed
   declarations found 2" (kind spelling 'removed_v6/must_not_draw_gen'
   missed) and never checks removed objects undrawn. C1 result stands on
   the reviewer's census above; fix before reuse on later chunks.
   Owner: U6-STORY-CHECK-FIX.
7. (b) Delivery package: chunk alone, no joined Units 1-5 + U6 C1 film.
   Note discloses it; Hadi's rule is chunk appended to the joined film.
   Owner: parent assembly (U6-C1-JOINED-FILM) when sending, or state
   chunk-alone explicitly in the send message.

## ARCHIVE findings

- Drum colour errors <=3.54e-04 (22 entries, ~0.09/255, invisible), drum
  matrix 2.07e-05 vs tol 2e-05 at f700-702, drum presence off-by-one at
  entrances f102/120/141 and f698-699 (within +/-1 frame sync; invisible
  in a 10 fps held draft). Disposition: lesson — refit tolerance/entrance
  frame for drum channels; no redraw for these alone.
- Head|Shaft colour 1.58e-04 at f435-445 (fleet, 2 frames) and Follow/ID/
  Role base colour <=3.05e-04 residuals: invisible, archive with above.
- Wrapper catching Exception in verify_* (see caveat): lesson for as-is
  wrappers — catch AssertionError only, or log exception type (it does).
- Selftest FAIL 23/26 travelling as information only is per pipeline
  freeze; the 3 failing checks map to must-fix 5 / owner-resolution —
  no separate archive row needed beyond must-fix 5.

## Critical-list coverage / limits

Covered: real product vs claims (ffprobe/hash/manifest), wrapper scope,
compare families spot-checked against dump+spec declarations (retime basis
GEN->ref 1-674), story order census, chunk note accuracy, floors/gate
blockers with owners. Not covered (named limits): audio content beyond
presence/duration/trim (REV-U6-AUDIO already done), phone legibility beyond
still inspection, loudness, joined-film join, frames outside C1, screen
floors themselves (rc 2, must-fix 3). No spelling/shape enumeration was
claimed by this review beyond the census patterns printed above.

Measured review time: ~5 min (est 20).
