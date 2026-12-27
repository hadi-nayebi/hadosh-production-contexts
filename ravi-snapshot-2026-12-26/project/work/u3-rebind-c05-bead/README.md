# U3-REBIND-C05-BEAD — c05 rebound on the reviewed bead fix, photo re-applied

Dec 26 2026, worker 25258e00. Skills: worker_build, section_zero_unit_upgrade.
Bead fix + GEN-C6 reviews right way before this job started (register).

## Why
Bead fix changed `u3_props.blend` (22a5d50d… → a81f68da…), `spec/arrows.json`,
`spec/intended-differences.json` and `compare_gen_u3.py` (daad52b4… → 31661ee2…),
so c05's draft manifest + compare pin were stale (stale-before.log: manifest
u3_props SHA and pin script/arrows/intended-differences SHAs differ from live).
Bead is undrawn in c05 (2949-3461; drawn f3926-3938 in c06); provenance rebound
honestly, nothing hand-edited. Delivered files in ~/workspace/your_files/unit3-c5/
frozen, untouched (SHAs below); redrawn frames are for later joined delivery only.

## What ran (logs beside this file)
- Dry run: from PROJ `python3 kit/dryrun_build.py unit3-build/spec --range 2949-3461`
  PASS all layers (dry-c05.log).
- Session 1 under blender.lock (queued 06:32-06:43 behind sibling rebinds,
  session1.sh/session1.log): build c05 2949-3461 rc 0, pre-apply blend
  `0c5c1e39…` (was 4d37ea4b…); L6d arrow children ['Shimmer bead | speedboat | rim']
  (bead undrawn here, compare judges presence); composition bad 32 = B033/Flash
  camera-children class + bead core/rim 0.0202 lift rows, information only;
  camera max pos err 3.21e-05; hide_render bad 0. Dump 2919-3491 (chunk ±30,
  same basis as before): EVALDUMP OK keys 1651 channels 1241 not_evaluated 0.
  Photo re-expose f2966 rc 0 (reexpose.log).
- Re-expose check: from PROJ `python3 unit3-build/check_photo_reexpose.py --manifest work/u3-photo-reexpose/manifest.json --gen unit3-build/dump-gen-c05/gen --ref unit3-build/dump-gen-c05/v6`
  PASS, 12 pins at 0.0000 px (check-reexpose.log), and re-run PASS after
  apply + re-dump (check-reexpose-postapply.log), so the derived PASS is
  re-runnable at the code-done state.
- Known-bad before apply: `python3 kit/photo_apply.py check --spec unit3-build/spec/photo.json --kind draft --blend unit3-build/Picture-03-GEN-c05.blend`
  FAIL by name rc 1, stale photo-apply record / exposure manifest / image
  (knownbad-preapply.log).
- Session 2 under blender.lock (queued 06:54-06:59, session2.sh/session2.log):
  photo apply --kind draft OK frame 2966 image B033-exposure-draft.png,
  applied blend `1caac6a2…` (was 1704572d…); re-dump 2919-3491 from the
  applied blend rc 0, so dump header, compare pin and draft manifest all
  bind the applied blend.
- Compare (cpulock): from PROJ `python3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c05 --gen gen --ref v6 --out work/u3-rebind-c05-bead/compare-c05.json`
  PASS fails 0 frames 2919-3491, judged matrix 455227 presence 489342
  colour 470698 head_geometry 6876 boat_arrow 6876 leader 1719 finite 964316
  removed 2, camera worst 3.553679504659075e-05 px (identical judged counts
  and worst to the pre-rebind record).
- Hostile pin: wrong proof-job label refused by name rc 4, nothing written
  (pin-hostile.log).
- Re-pin: `draft/pin_compare.py u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c05 gen v6 U3-COMPARE --by U3-REBIND-C05-BEAD --chunk c05 --write`
  pinned 5 inputs, honest PASS [2919,3491] (pin-c05.log; cpulock wait 460.6 s).
- Draft redrawn: render_chunk.sh u3 c05 … 4084, first attempt 07:11 took the
  slot, 172 frames step3/40%/samples1, draft-frames PASS recorded by
  render_chunk (draft-c05.log).
- Records (no caller command for required checks): every-frame-compare PASS,
  unit-gate PASS overall (G0/G8/G9/G10/G11 clear/FONT, gate-c05.json),
  photo-apply PASS (record-c05.log).
- verify-final.log (verify_final.py beside this file): manifest blend == live
  applied blend 1caac6a2…, all 7 manifest inputs and pin script + 5 pin inputs
  SHA-match live files, all 4 recorded checks PASS bound to the applied blend,
  172 draft PNGs.

## Boundary / limits
- Delivered C5 untouched: chunk b31cc73c…, joined e3131006…, still bd0e7da9…
  (read-only sha256 in stale-before.log and verify-final.log, identical).
- No manifest/pin hand-edited; both written by render prep / pin_compare.
- Not delivered; DAILY-U3-C6 still waits on the other rebinds + reviews.
  Q4 overlapping arrows and fleet threads in this chunk stay Hadi's judgment,
  unchanged by the rebind.
- Est 15 min, actual ~48 min (06:31-07:19): measured cause = lock queues —
  blender.lock 06:32-06:43 and 06:54-06:59 behind sibling rebinds, cpulock
  waits (pin 460.6 s, re-expose check + known-bad ~4.5 min); work itself at
  measured rates (build 3.5 min, dump 2.7 min, draft ~6 min), no loop.
