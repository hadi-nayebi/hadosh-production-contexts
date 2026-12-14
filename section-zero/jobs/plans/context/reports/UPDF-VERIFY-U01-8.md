# UPDF-VERIFY-U01-8 — verify row 7182 (row 7183)

Producer report, 2026-12-13 20:06 EST, dispatcher worker. json_writes 0.
Zero GitHub calls. Scene JSON read-only; live untouched.

## APPLY landed
Row 7182 UPDF-APPLY-U01-8 status done, review effective yes; landed
staging commit d3f4424 on muse/sz-next (plans/jobs/ctx/7182.md review
block, jobs/ledger/stage-20261213-000924.json).

## Real frame check
Frames 783/785/786/792 @30fps = 26.10/26.167/26.20/26.40 s (row times
26.10/26.185/26.40; peak falls between f785/f786) from staged root
work/7184-root via tools/render_slot.sh warm lane, 4 PNGs 1280x720
scratch/7183/ + contact_crop.jpg. b8-numbers/pulse keys identical in
work/7182-root and work/7184-root.
Eyeball: "1, 2, 3..." numerals largest at f786.
Cream-mask area 1609 -> 2029 -> 2188 -> 1921 px; left edge
x570 -> 556 -> 554 -> 565. Diffs confined to x554-812 y405-447.
Vs approved p09.jpg meanabs 1.14/1.12/1.13%, smallest at peak frame.

## One pulse (keys + ear/ASR)
- b8-numbers scale {base 1, add pulse-numbers-b007}, brightness
  constant 1, reflection scale {base 1, add pulse gain 0.7142857}.
- check_numbers.py on staged root: scale single local maximum
  1.1400@26.185, brightness flat (no maxima), reflection single
  maximum 1.1000@26.185. Pristine stacked: scale 1.3066@26.247 +
  brightness 1.55@26.217.
- "numbers," ASR 26.225-26.545 (captions.json B007); NUM onset
  26.205 per signal mention; peak 26.185 = onset - 20 ms.

## Verdict
PASS. Table row appended to plans/context/units/unit-01/VERIFY.md.
No -R redo minted.

## STATS
STATS new_items=2 sourced_items=6 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
- Single scale maximum 1.1400@26.185, brightness flat, reflection 1.1000@26.185 (check_numbers.py, staged root)
- Numeral mask area peaks f786 2188px vs 1609/1921 neighbours (scratch/7183 PNGs)
- APPLY 7182 landed staging d3f4424, effective yes (plans/jobs/ctx/7182.md)
- Peak 26.185 = NUM onset 26.205 - 20 ms (signal mention; captions.json B007 numbers 26.225)
