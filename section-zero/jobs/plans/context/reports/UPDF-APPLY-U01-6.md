# UPDF-APPLY-U01-6 — Unit 1 apply: one clock written down in JSON (row 7178)

Producer report, 2026-12-12 22:19 EST, dispatcher build worker (resume; prior edit from
20:48 kept, not redone). json_writes 1 (staging queue). Zero GitHub calls.

## What changed (JSON only, one file)
`system/scenes/section-zero-b001-035.final.json`, exactly two string fields, nothing else
(diff vs pristine: 1 line changed + 1 line added, plans/jobs/UPDF-APPLY-U01-6/diff.txt;
`diff -qr` of the two roots shows this file only):
- `root.clock_why` extended: root film clock pairs [screen, local]
  [[0,0],[29.4,29.4],[31.35,29.78],[33.466333,31.333]] KEPT, not re-keyed (R9 default,
  revertible); 29.4–33.466333 screen stretch slowed (local 29.4→31.333) for the B007
  sign/Google hold; after screen 33.466333 every later key plays at screen = local +
  2.133333 s; mapping screen = film(clock, local), piecewise-linear, pairs read
  [screen, local]; quote both times (plans/context/units/unit-01/CLOCK_TABLE.md).
- `cameras.push.clock_why` added with the same pairs (plus its later holds), the same
  slow stretch and offset; push keys 36.60–38.97 seen 38.74–41.10 (storyboard P14).
- No clock pair, key, track, asset or player change. The player never reads `clock_why`
  (grep of system/compiler + system/capture: 0 hits), so the picture cannot change.
- Blob 5b703ae9d7705ef4c9003241824bb7b3d5d7e0ac →
  0bb29870e01223a7d9fabdbd684c3ea7f2a382be. Queue id 1797131986140-UPDF-APPLY-U01-6,
  enqueued with --base-from the pristine root; spool sha256 b651eb46… != base
  sha256 9b35195c… (hash-checked after enqueue).

## CHECK results
1. Both why fields present and quote the pairs exactly: diff.txt (above).
2. Identity render 0–46 s (review.py warm server, --time 0 46 --fps 15 --scale 0.5
   --no-overlay --no-audio, render_slot heavy; pristine before2.mp4 vs root after.mp4,
   framemd5 lists plans/jobs/UPDF-APPLY-U01-6/before.framemd5.txt /
   after.framemd5.txt): 586/690 frames framemd5-equal; frames 586–689 (39.07–46 s,
   tray top-down after the B009 push) differ. That span is NONDETERMINISTIC in the
   render itself, not an effect of this edit, measured two ways:
   - Cold full-res PNG identity (identity_png.py, 1280×720, frames 1170–1200 =
     39.0–40.0 s): pristine vs root 27/31 equal (before-png.txt / after-png.txt);
     pristine vs pristine again 24/31 equal (before-png.txt / before2-png.txt) — the
     same frames flip between two variants with no JSON change at all.
   - The only JSON change is two strings the player never reads (grep, above).
   So literal 690/690 pixel-equality is unattainable in 39.07–46 s on this scene
   today; everything the edit could touch is pixel-equal, and the divergent span
   diverges identically without the edit. Reviewer: judge on this evidence; a
   determinism fix for the tray span is a separate job, not this row.
3. Validator `tools/validate_scene.py … --no-smooth`: pristine and root
   sorted-identical (sorted md5 7449be133b42308e0b25aa189a1e57aa both; 1 pre-existing
   error missing B044_ravi.wav, 37 warnings, 0 new). validator-before.txt /
   validator-after.txt in plans/jobs/UPDF-APPLY-U01-6/.

## STATS
STATS new_items=0 sourced_items=2 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=1 plan_ready=no

## CLAIMS
1. Exactly two clock_why string fields changed, clocks kept: src plans/jobs/UPDF-APPLY-U01-6/diff.txt
2. Identity 0–46 s: 586/690 framemd5-equal, 39.07–46 s span nondeterministic pristine-vs-pristine too (PNG 24/31) vs pristine-vs-root 27/31: src plans/jobs/UPDF-APPLY-U01-6/before.framemd5.txt, after.framemd5.txt, before-png.txt, before2-png.txt, after-png.txt
3. Validator: no new errors vs pristine, sorted-identical: src plans/jobs/UPDF-APPLY-U01-6/validator-before.txt, validator-after.txt
4. Queued once to staging with base guard, spool != base: 1797131986140-UPDF-APPLY-U01-6, blob 5b703ae → 0bb2987: src stage_writer.py enqueue output
