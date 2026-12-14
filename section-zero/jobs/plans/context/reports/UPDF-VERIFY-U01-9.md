# UPDF-VERIFY-U01-9 — verify row 7184 (row 7185)

Producer report, 2026-12-13 20:19 EST, dispatcher worker. json_writes 0.
Zero GitHub calls. Scene JSON read-only; live untouched.

## APPLY landed
Row 7184 UPDF-APPLY-U01-9 status done, review effective yes
(plans/jobs/ctx/7184.md; stage ledger stage-20261213-022247).

## Real frame check
Frames 909/921/930/984 @30fps = 30.30/30.70/31.00/32.80 s from staged
root work/7184-root via tools/render_slot.sh RENDER_SLOTS=1, cold
capture2 (venv-capture), 4 PNGs 1280x720 scratch/7185/ + contact_crop.jpg.
Eyeball crop: 30.30 CRT fork diagram, no Google; 30.70 diagram off,
screen blank; 31.00 Google fully up; 32.80 Google held.
Frame diff 921->930 = 1725 px over 32/255, bbox x887-999 y343-391
(Google lettering); 909->921 = 3 px (faint diagram fade).
Vs groundtruth/v1/p11.jpg (32.8): f984 meanabs 2.296 (0.901%),
px over 32 = 0.0001%; f930 meanabs 2.527 (0.991%).

## Ear/ASR + keys
- b8-google opacity screen 30.4394->30.9450, revealDown complete
  30.9450; crt-diagram/step off 30.400 (staged b001-005.json keys,
  plans/jobs/UPDF-APPLY-U01-9/check.txt).
- "Google" spoken 30.965-31.145, line ends 31.505
  (groundtruth/captions.json B007, asr_matches_text true).
- Logo complete 0.020 s before onset, fully up at the 31.00 frame
  through the word. Was complete 32.230 (0.77 s after line end).

## Verdict
PASS. Table row appended to plans/context/units/unit-01/VERIFY.md.
No -R redo minted.

## STATS
STATS new_items=2 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
- Google fully up at 31.00 frame, absent 30.30/30.70 (scratch/7185 PNGs + contact_crop.jpg eyeball)
- f984 vs p11 meanabs 2.296 (0.901%), px over 32 = 0.0001% (pixel diff)
- Logo complete 30.945 screen, crt off 30.400 (staged b001-005.json; check.txt)
- Spoken Google 30.965-31.145, logo 0.020 s before onset (captions.json B007)
- APPLY 7184 done, review effective yes (plans/jobs/ctx/7184.md)
