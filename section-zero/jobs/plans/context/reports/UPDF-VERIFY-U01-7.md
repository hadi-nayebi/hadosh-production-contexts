# UPDF-VERIFY-U01-7 — verify row 7180 (row 7181)

Producer report, 2026-12-13 19:58 EST, CTXREV-1953-1213 worker A. json_writes 0.
Zero GitHub calls. Scene JSON read-only; no live edit.

## APPLY landed
Row 7180 UPDF-APPLY-U01-7 status done, review effective yes; landed
staging commit 457a7a3 on muse/sz-next (plans/jobs/ctx/7180.md review
block, jobs/ledger/stage-20261212-235923.json).

## Real frame check
Rendered frames 765/767/771 @30fps = 25.50/25.567/25.70 s (row times
25.50/25.565/25.70; 25.565 falls between f766/f767, f767 is 2 ms past
peak) from staged root work/7184-root via tools/render_slot.sh heavy
lane, single render worker, cold capture2 (warm review server down;
work/7182-root has no system/capture/capture2.py — first attempt rc=2,
no frames; pulse keys verified identical in 7182/7184/7192/8464 roots).
3 PNGs 1280x720: scratch/7181/00765.png, 00767.png, 00771.png +
contact_crop.jpg. Scene load 85.5 s, 3 frames 6.3 s.
Eyeball (contact_crop.jpg): WORDS label largest in middle frame.
Measured mint-mask label width: 219 px @25.50 -> 244 px @25.567 ->
236 px @25.70 (ratio peak/pre 1.114 vs JSON scale ratio 1.112).
Frame diffs confined to label bbox x261-508 y484-539:
765vs767 7199 px>32/255, 767vs771 3571 px>32.
Vs approved panel p09.jpg (26.26 s numbers peak, different moment):
f765 meanabs 2.969 (1.164%), f767 meanabs 3.502 (1.374%) — larger at
the WORDS peak as expected; otherwise same panel picture.

## Peak vs onset (ear/ASR + keys)
- Captions (plans/context/units/unit-01/groundtruth/captions.json,
  B007 Ravi TTS take @23.565): "words" 25.585-25.985, onset 25.585.
- Staged keys: pulse-words-b007 cue say-words-b007=25.485, attack
  0.08, amount 0.125, release 0.35 (b006-010.json); b8-words scale
  {base 1, add pulse-words-b007} (b001-005.json).
- Exact peak 25.485+0.08 = 25.565; scale 1.0115@25.50 / 1.125@25.565 /
  1.0836@25.70. check_pulse.py re-run on work/7182-root: single
  sampled maximum 1.1249@25.57, numbers peak 26.185, gap 0.620 s.
- Peak - onset = -0.020 s; |diff| 0.020 <= 0.03 s. PASS criterion met.
  (Was 25.77 peak, 0.205 s late, pre-APPLY.)

## Verdict
PASS. Table row appended to plans/context/units/unit-01/VERIFY.md.
No -R redo minted. Curiosity: PROPOSED words/numbers pair-gesture
line added to plans/context/B007.md (identical bounce 0.620 s apart
reads as two bounces, not one pair idea; A/B echo/hold, ARC-1).

## STATS
STATS new_items=2 sourced_items=6 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
- Peak 25.565 vs "words" onset 25.585, diff -0.020 s <= 0.03 (captions.json B007 + staged b006-010.json cue/signal)
- WORDS label widest at f767 25.567: 244 px vs 219/236 px neighbours (scratch/7181 PNGs)
- APPLY 7180 landed staging 457a7a3, effective yes (plans/jobs/ctx/7180.md)
- Numbers peak 26.185, 0.620 s after words peak (check_pulse.py on work/7182-root)
