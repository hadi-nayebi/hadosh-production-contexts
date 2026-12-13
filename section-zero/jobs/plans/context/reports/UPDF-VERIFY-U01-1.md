# UPDF-VERIFY-U01-1 — verify row 7168 (row 7169)

Producer report, 2026-12-12 23:05 EST. json_writes 0. Zero GitHub calls.

## Real frame check
Sequential render f0–369 @30 fps 1280×720 from staged root scratch/7168b-root
(b001-005 blob 4f648121) via tools/render_slot.sh RENDER_SLOTS=1 (ticket 243,
waited 409 s, render 478 s). Saved 1.9/2.3/2.93/4.0/7.0/8.0/10.4/10.6/12.31 s.
Eyeballed contact sheet vs groundtruth/v1: WORDS landed 2.3, NUMBERS 2.93,
ENGLISH 7.0 (page mid-turn), count + curl 10.4, flash 12.31 = p05.
Panel-time pixel diff vs p01–p05 (meanabs/255): 0.90/0.91/0.91/0.91/0.91% ≤1%;
pixels differing >32/255: 0.000–0.001%. Evidence: scratch/7169/.

## Offsets
Five groups (crt-light/words/numbers/english/count) clockless in staged JSON;
first keys = screen (1.0653/1.7230/2.4717/6.2644/9.5987); 16/16 CLOCK_TABLE
items of the five groups in 1.07–10.68 s offset 0.000. Remaining 0–14.1 s
offset rows: book turning-page-2 +0.063 / turning-page-3 +0.158 only, already
row 9160 UPDF-APPLY-U01-BOOK pending; no -R minted (duplicate).

## Verdict
PASS. Table row in plans/context/units/unit-01/VERIFY.md (created).

## STATS
STATS new_items=1 sourced_items=6 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
- Panel pixel diff 0.90–0.91% ≤1% (scratch/7169 PNGs vs groundtruth/v1 p01–p05)
- Five groups clockless, offsets 0.000 ×16 (staged b001-005 blob 4f648121)
- Book remainder +0.063/+0.158 already row 9160, no duplicate -R
