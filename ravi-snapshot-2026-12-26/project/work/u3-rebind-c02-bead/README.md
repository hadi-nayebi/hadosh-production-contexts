# U3-REBIND-C02-BEAD — c02 rebound on the reviewed bead fix

Dec 26 2026, worker 36b7cbbb. Skills: worker_build, section_zero_unit_upgrade.
Bead fix + GEN-C6 reviews right way before this job started (register).

## Why
Bead fix changed `u3_props.blend` (22a5d50d… → a81f68da…), `spec/arrows.json`,
`spec/intended-differences.json` and `compare_gen_u3.py` (daad52b4… → 31661ee2…),
so c02's draft manifest + compare pin were stale (stale-before.log: manifest library
SHA and pin script/arrows/intended-differences SHAs all differ from live).
Bead is undrawn in c02 (843-1302); provenance rebound honestly, nothing hand-edited.

## What ran (logs beside this file)
- Dry run: from PROJ `python3 kit/dryrun_build.py unit3-build/spec --range 843-1302`
  PASS all layers (dry-c02.log; cpulock queue made it ~4 min).
- Build+dump one Blender session under blender.lock (session.sh/session.log):
  build c02 843-1302 rc 0, blend `253767d9d8c90b06…` (was 6d5caa57…);
  L6d arrow children [] (bead scope-dropped, undrawn here); composition bad 22 =
  B033/Flash camera-children class at f1/f1022, information only, compare judges.
  Dump 813-1330 (chunk ±30, same basis as before): EVALDUMP OK keys 1582
  channels 1238 not_evaluated 0.
- Compare (cpulock): from PROJ `python3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c02 --gen gen --ref v6 --out work/u3-rebind-c02-bead/compare-c02.json`
  PASS fails 0 frames 813-1330, judged matrix 398911 presence 415954 colour 398911
  camera_px 7546 finite 819060 removed 2, camera worst 0.010525775749990847 px
  (identical judged counts/worst to pre-rebind record).
- Hostile pin: wrong proof-job label refused by name rc 4, nothing written
  (pin-hostile.log).
- Re-pin: `draft/pin_compare.py u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c02 gen v6 U3-COMPARE --by U3-REBIND-C02-BEAD --chunk c02 --write`
  pinned 5 inputs, honest PASS [813,1330] (pin-c02.log).
- Draft redrawn: render_chunk.sh u3 c02 … 4084, queued behind c01 dump on
  blender.lock (14 busy attempts 06:11-06:15, bounded retry), 154 frames
  step3/40%/samples1, draft-frames PASS recorded by render_chunk (draft-c02.log).
- Records (no caller command for required checks): every-frame-compare PASS,
  unit-gate PASS (G0/G8/G9/G10/G11/FONT, gate-c02.json), plus the pre-existing
  extra every-frame-compare-c02 re-recorded so no stale-bound PASS remains
  (record-c02.log, record-c02-extra.log).
- verify-final.log: manifest blend == live blend, all 7 manifest inputs and all
  5 pin inputs + pin script SHA-match live files, all 4 recorded checks PASS and
  bound to the new blend, 154 draft PNGs.

## Boundary / limits
- Delivered C5 files untouched: chunk b31cc73c…, joined e3131006…, still bd0e7da9…
  (read-only sha256sum check).
- No manifest/pin hand-edited; both written by render prep / pin_compare.
- Not delivered; DAILY-U3-C6 still waits on the other rebinds + reviews.
- Est 15 min, actual ~28 min (05:58-06:26): measured cause = cpulock queues
  (dry run, compare 33.9 s wait, pin 49 s, record 111 s) + blender.lock queue
  behind c01 dump (~5 min); work itself at measured rates, no loop.
