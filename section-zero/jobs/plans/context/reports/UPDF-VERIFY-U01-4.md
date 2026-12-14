# UPDF-VERIFY-U01-4 — verify row 7174 (row 7175)

Producer report, 2026-12-13 20:21 EST, CTXREV-2020-1213 worker.
json_writes 0. Zero GitHub calls. Scene JSON read-only; live untouched.

## APPLY landed
Row 7174 UPDF-APPLY-U01-4 status done, review effective yes
(plans/jobs/ctx/7174.md, REV-2043): title/crt-text group clocks folded
into keys, identity render 288/288 md5-equal before/after.

## Real frame check
Frames 788/885 @30fps = 26.267/29.50 s (row times 26.26/29.5) from
staged root work/7184-root via tools/render_slot.sh fast lane, single
render worker, warm capture, 2 PNGs 1280x720 scratch/7175/00788.png
00885.png + contact_00788.jpg contact_00885.jpg (scene load 108.2 s).
Pixel diff vs groundtruth/v1 (meanabs/255): p09@26.267 meanabs 2.825
(1.108%), px>32/255 0.5636% bbox x384-831 y51-446 (numerals/labels);
p10@29.50 meanabs 2.295 (0.900%, <=1% pass), px>32 0.0012%.
Eyeball: p10 sign LANGUAGE MODELS dropped on rear bench, bulb lit on
CRT, daylight/warm tint match panel; p09 same table picture, numerals
smaller/less bright than panel.
p09 >1% cause is NOT the 7174 clock fold: p09 was captured at the old
stacked numbers-pulse peak 26.257 (groundtruth/v1/INDEX.csv); later
APPLY rows 7180/7182 moved words peak to 25.565 and numbers peak to
26.185 and removed stacked brightness, both verified PASS (7181/7183
rows in VERIFY.md; 7183 measured p09 diff 1.12-1.14% at its frames).
At 26.267 the single pulse is decaying, so numerals differ from the
old-peak panel. Minting UPDF-APPLY-U01-4-R would re-break 7180/7182;
no -R (same precedent as 7169 book-group note).

## One clock (keys re-measured, work/7184-root b001-005.json)
No ancestor clock on any listed node (title/crt-text clockless).
First key times = CLOCK_TABLE.md screen times, offset 0.000:
title-warm-tint 27.9399, b8-rear-daylight 28.7066, b8-transformer
28.7266, b8-title-contact 28.7666, b8-crt-step 23.9000.
Ear/caption: B007 "language model" in captions.json beat window
23.9-33.478, speech 23.565-31.505; sign keys 28.71-28.77 land inside
the spoken phrase, sign fully dropped by p10 29.5 frame.

## Verdict
PASS for the 7174 clock fold (p10 <=1%, offsets 0.000, picture
identity already proven 288/288 by APPLY; p09 residual fully explained
by later verified pulse rows). Table row appended to
plans/context/units/unit-01/VERIFY.md. No -R redo minted.
Curiosity PROPOSED: B007 weakest moment is the sign drop — LANGUAGE
MODELS lands on the rear bench far from the CRT bulb that lights at
the same beat, so eye must choose; A/B a brief warm-tint bridge from
bulb to sign (tint already keyed 27.94) so the two read as one idea
(ARC-1 opening promise; source: p10 frame scratch/7175/00885.png).

## STATS
STATS new_items=2 sourced_items=6 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
- p10@29.50 diff 0.900% <=1%, sign dropped + bulb lit (scratch/7175/00885.png vs groundtruth/v1/p10.jpg)
- p09@26.267 diff 1.108%, residual = post-7182 single pulse vs old stacked peak panel (INDEX.csv p09 26.257; VERIFY.md 7183 row)
- Listed nodes clockless, first keys = screen times offset 0.000 (work/7184-root b001-005.json vs CLOCK_TABLE.md)
- APPLY 7174 done effective yes, identity 288/288 (plans/jobs/ctx/7174.md)
