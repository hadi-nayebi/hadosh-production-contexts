# UPDF-APPLY-U01-BOOK — book group turning-page keys (row 9160, 2026-12-13 00:46 EST)

Already landed by row 7176 (UPDF-APPLY-U01-5), which folded the `book` group clock
(computer/book/tray) and noted it closes this row: plans/context/reports/UPDF-APPLY-U01-5.md:12.
Staging ledger plans/jobs/ledger/stage-20261212-233424.json:3-6: landed-staging,
commit fc85c6d10070b2b55725b14fb0f958febbacd882, b001-005 blob 37b5c68c0554 -> 3169432ad867.
No duplicate enqueue here (json_writes 0; re-folding would be a no-op). This run re-measured
this row's own CHECK on that landed fold. Zero GitHub calls, live untouched.

## CHECK (measured this run)
1. Offsets (plans/jobs/UPDF-APPLY-U01-BOOK/check.py -> check.txt; screen times
   plans/context/units/unit-01/CLOCK_TABLE.md:19,24):
   - pristine (7176-root-pristine, book clock present): turning-page-2 key 6.095 offset +0.0650,
     turning-page-3 key 6.4189 offset +0.1611.
   - landed fold (7176-root, book clock None): turning-page-2 [6.158180976, 6.767871587]
     offset +0.0018; turning-page-3 [6.577367537, 7.187058149] offset +0.0026. Both <= 0.02.
   - descendant 7180-root (blob 42da2030351c, after row 7180): same times, book clock None.
2. Identity render 0-14.1 s: frames 0-423 @30 fps, 424 frames, half resolution 640x360 PNG
   (stage scale 0.5; full-size was ~2-3 frames/min under load, R18 reviewer method),
   sequential every frame, cold, render_slot heavy, venv-capture.
   Pristine vs landed-fold root: 424/424 per-frame md5 equal, list md5
   2b6789497c6f44ccd570a376e737a172 both, 213 distinct frames.
   Evidence: plans/jobs/UPDF-APPLY-U01-BOOK/before.txt, after.txt, render.log, identity_half.py.
3. Numeric equivalence of the fold itself (row 7176, book subtree included):
   360,000 samples, 0 span/frame mismatches, max |diff| 8e-08
   (plans/context/reports/UPDF-APPLY-U01-5.md CHECK 2).

## STATS
STATS new_items=0 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
1. Book clock folded and landed on staging by row 7176, closing this row: src plans/context/reports/UPDF-APPLY-U01-5.md:12, plans/jobs/ledger/stage-20261212-233424.json:3
2. turning-page-2/3 offsets +0.0018/+0.0026 <= 0.02 (was +0.0650/+0.1611): src plans/jobs/UPDF-APPLY-U01-BOOK/check.txt, plans/context/units/unit-01/CLOCK_TABLE.md:19
3. Identity 0-14.1 s 424/424 pixel-equal (half-res) pristine vs landed fold: src plans/jobs/UPDF-APPLY-U01-BOOK/before.txt, plans/jobs/UPDF-APPLY-U01-BOOK/after.txt
