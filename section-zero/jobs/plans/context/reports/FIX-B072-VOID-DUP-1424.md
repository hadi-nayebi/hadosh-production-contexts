# FIX-B072-VOID-DUP-1424 report (row 18811, 2026-12-13 14:56 EST) — done-unreviewed, json_writes=1

Duplicate removed and landed on staging (muse/sz-next) via stage_writer only.
GitHub calls by this worker: 0. Live branch untouched.

## Diff (exactly the duplicate block)
- Target: system/scenes/section-zero/b072-075a.json
- Base blob 93ac4ea7e6ae4e1d24fbed26984f0bb6c4be01cc (= state.json rem at claim,
  mirror work/inbox-val copy hash-verified equal)
- Removed lines 367-370 only: the assets["computer-void"] block
  (src assets/computer/void.png + LAYER-B073-1 note). 0 lines added.
- Surviving single definition: system/scenes/section-zero/b046-050.json
  assets["computer-void"] = {src: assets/computer/void.png, sha256: afc5c7a8...}
  (same src; pattern = row 5952 ATOM-VOID-REGISTER-ONCE for b056-060).
- Node skel-black-b072-075a (asset computer-void, box [0,0,1280,720],
  time [525.250023,550.757564]) and all other keys byte-unchanged.
- Fixed blob b6e2eb6db9ac6754c6aeeb1d16bfd9a9c943547b != base 93ac4ea7.

## Landed proof
- First enqueue spool 1797190385607-FIX-B072-VOID-DUP-1424 was dropped by the
  stage_writer loop: LOG 14:37:36 LOOP ERROR RemoteDisconnected after take_all,
  queue emptied, head/rem unchanged, no ledger (generic exception path does not
  put_back; spool dir retained). Same batch also dropped spool
  1797190341145-11161 (not this row; its owner must re-enqueue).
- Re-enqueued spool 1797190713016-FIX-B072-VOID-DUP-1424 (base guard passed,
  base = rem). Landed batch bc74e5dac812c904ada35fcb38af1817773421e2
  2026-12-13 14:43:08 EST, ledger plans/jobs/ledger/stage-20261213-144308.json
  entry FIX-B072-VOID-DUP-1424 files=[system/scenes/section-zero/b072-075a.json].
- state.json rem[b072-075a] = b6e2eb6d = spool blob != base. queue 0.

## Validator (crash -> SUMMARY, no defined-twice)
- Before (mirror at base): tools/validate_scene.py --no-smooth root scene
  crashes ValueError: include section-zero/b072-075a.json#/assets:
  "computer-void" is defined twice (work/18811/validator_before.txt, rc1).
- After (work/18811/val = mirror + landed fragment blob b6e2eb6d; 72 caption
  PNGs missing from the mirror seeded into the scratch copy only, each
  rem-blob-matched, no staging write): runs to
  SUMMARY 73 errors, 37 warnings; 172 beats (work/18811/validator_landed.txt).
  "defined twice" count 0; no computer-void error. Remaining 73 errors are
  pre-existing unrelated (variants/asset/caption classes), delta from this
  change = crash removed, no new error class. Pre-seed run: SUMMARY 145/37
  (work/18811/validator_after.txt), difference = mirror-missing PNGs.
- Mirror caveat: work/inbox-val lags head bc74e5d for other files (b046-050 /
  root differed from rem at claim); fragment under test is byte-equal to rem.

## 390px still (rc0, viewed)
- review.py (warm server, --queue-timeout 300) --time 530 531 --fps 2
  --scale 0.3047 --no-overlay --no-audio on work/18811/val root scene:
  rc0, work/18811/b073_390.mp4; frame work/18811/b073_390.png 390x218.
  Viewed: dark computer-void background, house-direction arrows centre,
  caption "Pulling back from the house local space, the arrows draw together
  into the shared direction for house." No scratch dedupe: fragment in val
  is the landed blob b6e2eb6d.
- Earlier attempts: cold render OOM/target-crashed; warm render failed
  "source image cannot be decoded" until mirror-missing PNGs were seeded
  into scratch (above). Both unrelated to this change.

Rows 16931/16971 not flipped here; their validator/390px proof is unblocked.
STATS new_items=1 sourced_items=4 duplicates=0 playbook_defects=1
CLAIMS:
1. Diff = 4-line duplicate block removed, node unchanged. src: work/18811/root/system/scenes/section-zero/b072-075a.json
2. Landed bc74e5d, rem b6e2eb6d != base 93ac4ea7. src: plans/jobs/ledger/stage-20261213-144308.json
3. Validator crash -> SUMMARY 73/37, defined-twice 0. src: work/18811/validator_landed.txt
4. 390x218 still rc0 viewed. src: work/18811/b073_390.png
