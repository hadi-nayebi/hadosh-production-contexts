# UPDF-APPLY-U01-5 — Unit 1 apply: B008 handoff/tray one clock (row 7176)

Producer report, 2026-12-12 EST, dispatcher build worker. json_writes 2 (staging queue). Zero GitHub calls, live untouched.

## What remained when this row ran
Rows 7168/7170/7174 already folded the words/numbers, writing, title and crt-text group
clocks, so handoff-writing-set, handoff-words/numbers, handoff-google, handoff-rear-bench-mask
and handoff-title-contact already had extra offset ~0. The extra +0.77 s still lived in three
group clocks: `computer` (in-film-2, handoff-screen-wakes) and `book` (in-film-4,
handoff-book-shadow/handoff-rest-shadow) in b001-005.json, and `tray` (in-film-5,
tray-landing/tray-contact-shadow) in b006-010.json (the row's target_file). All three were
folded; folding `book` also closes the turning-page offsets of pending row 9160
UPDF-APPLY-U01-BOOK (same fold, noted for the dispatcher/reviewer, row not flipped here).

## What changed (JSON only, two fragments)
- system/scenes/section-zero/b001-005.json: groups `computer` and `book` now have NO `clock`;
  each clock folded into its subtree keys/spans/frames by exact inverse
  (plans/jobs/UPDF-APPLY-U01-5/fold_clocks.py, adapted from UPDF-APPLY-U01-4), so JSON key
  time = film-local time. Blob 37b5c68c0554 -> 3169432ad867.
- system/scenes/section-zero/b006-010.json: group `tray` likewise. Blob cf40f63816b9 -> 9af3b65ffb44.
- Root film clock untouched: screen = JSON + root mapping only, no extra +0.77.
- Parsed diff vs pristine: only the three groups differ; everything else identical.

## Base
7172-root copied twice to 7176-root / 7176-root-pristine before editing (diff clean).
Pristine blobs = staging rem / queued base (b001-005 37b5c68, b006-010 cf40f63);
root final.json carries row 7172's queued cue edit, not enqueued here.

## CHECK results
1. Offsets (offsets.py -> offsets.txt; before: offsets-before.txt): all 11 CLOCK_TABLE
   handoff/tray nodes extra offset (table screen - root-screen of JSON key) within
   -0.0033..+0.0034 s, 0 ancestor clocks. Before: handoff-screen-wakes, handoff-book-shadow,
   handoff-rest-shadow, tray-landing, tray-contact-shadow at +0.7633..+0.7667 with ancestor
   clocks computer/book/tray; the other 6 already ~0 from rows 7168/7170/7174.
2. Numeric equivalence (equiv.py -> equiv.txt): 360,000 samples (1/240 s, 0-50 s) over every
   track/span/frame of the three subtrees, old via clock vs new folded: 0 span/frame
   mismatches, max |diff| 8e-08.
3. Identity render 33.48-38.58 s: frames 1004-1158 @30 fps, 155 frames, 1280x720 PNG, cold,
   overlay hidden, no audio (identity_png.py, render_slot heavy, venv-capture).
   Before vs after 155/155 md5-equal (list md5 0beaa0f8bf54e6f16f809408df70e4ea, 102 distinct;
   first after attempt screenshot-timed-out at frame 1036 under load, retry with 180 s
   screenshot timeout completed; render.log).
4. Validator --no-smooth: sorted-identical to pristine (41 lines each; 1 old error missing
   B044_ravi.wav, 0 new). validator-7176-root.txt / validator-7176-root-pristine.txt.

## STATS
STATS new_items=0 sourced_items=11 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=2 plan_ready=no

## CLAIMS
1. Three group clocks (computer/book/tray) removed and folded, picture unchanged: src fold_clocks.py, removed_clocks.json
2. All 11 handoff/tray nodes extra offset <=0.0034 s, 0 ancestor clocks: src offsets.txt (before offsets-before.txt)
3. Numeric equivalence <=8e-08, 0 mismatches over 360,000 samples: src equiv.txt
4. Identity 33.48-38.58 s pixel-equal: src before.txt/after1.txt, render.log
5. Validator: no new errors vs pristine: src validator-7176-root.txt, validator-7176-root-pristine.txt
6. Queued to staging once: 1797136330332-UPDF-APPLY-U01-5 (stage_writer enqueue --base-from
   pristine; spool blobs 3169432ad867/9af3b65ffb44 != base 37b5c68c0554/cf40f63816b9)
