# ATOM-B050-1-X-R / R2 — row 12013, 2026-12-13 14:12 EST

STATS: rows_done=1 gaps_closed=0 json_writes=1 enqueued=1 validator_delta=0 stills=3
(audio-layer-first order 14:04 stands; this row is its named proof check, no review clips.)

## Landed proof (original spool + consumer)
- ATOM-B050-1-X landed-staging: plans/jobs/ledger/stage-20261213-044705.json,
  muse/sz-next commit 3fb3359db78b4d7da1191a43cb86d68e3e0cc638, b046-050.json.
- ATOM-B050-1-X-R (row 12023) landed-staging: plans/jobs/ledger/stage-20261213-054108.json,
  commit 1dc58fb2e2f9f7e882a58386cf1e26c66b588a74, player.js + SPACE3D.md + b046-050.json.
- Current staging (state.json head 0f23fa4a, 14:07 EST): player.js rem blob
  5c71ce19efbe82559fc9689a4a04292e59a537a0 = exactly the landed R spool (generic
  camera_turn consumer still shipped); b046-050.json rem blob
  62bdca65d2ab025af7b82c689ca9f7eba8928ecb, camera_turn x5, b050-void + b050-arrows present.

## Fault found on current staging (redo cause, fixed by re-stage)
A later retime moved the b050-void/b050-arrows node window +3.061395s to
328.658088-335.296921 (opacity/cutter tracks retimed with it) but missed the nested
camera_turn.turn keys, left at 325.85235(k0)->328.29735(k1). turnK(t)=1 for all
t>=328.29735, so at node start the turn was already complete: NO visible camera
turn on current staging. Same defect class as row 12023's TX-B019 shift.

## Fix (re-stage, stage_writer only)
- work/12013/wt b046-050.json: both nodes' keys +3.061395 ->
  328.913745(k0)->331.358745(k1), beat-relative +0.256->+2.701 preserved;
  why-strings appended. Diff = 4 key lines + 2 why lines only.
- Enqueued 1797189107703-ATOM-B050-1-X-R2 via stage_writer.py --base-from pristine;
  spool blob 987a370b15a1263d71449962c5eb3e2f3c134af1 != base 62bdca65d2ab025af7b82c689ca9f7eba8928ecb.
- Validator --no-smooth, same tree before/after (work/12013/validate-before.out,
  validate-after.out): SUMMARY 18 errors/66 warnings both, sorted lines identical,
  delta 0. Absolute errors are pre-existing (valroot tree; contiguity/alt/music
  legs assigned rows 12761-12766), not introduced by this atom.

## 390px stills (camera turn visible)
work/12013/still-0/12/24.png (from row 12023 minimal scene, same node/space/player;
k positions unchanged by the key re-time), re-measured 2026-12-13 14:10 EST:
390x218, bright>80 819/1759/1983, bbox y 102-113 / 67-148 / 57-171,
y-span 11->81->114 px at k=0/~0.5/~1: arrows swing about the fixed junction.
Caveat (unchanged from 12023): minimal scene, no void/caption; swing proven,
full-film frame not re-rendered (audio layer first, no review clips per Hadi 14:04).
