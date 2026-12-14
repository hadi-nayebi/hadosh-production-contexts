# UPDF-VERIFY-U01-13 + UPDF-VERIFY-U01-25 — verify rows 7192 / beat anchors (rows 7193, 7208)

Producer report, 2026-12-13 20:47 EST, CTXREV-2043-1213 worker.
json_writes 0. Zero GitHub calls. Scene JSON read-only; live untouched;
no scene/live/TRANSCRIPT_LOCKED edit. No new render: existing 29.5 s
frames cover p10.

## 7193 UPDF-VERIFY-U01-13 (verifies 7192 sign-id rename) — PASS
APPLY 7192 done, review effective yes, landed staging 8cf506d
(plans/jobs/ctx/7192.md). Fresh grep of staged root work/8464-root
(newest local staged root; identical result in work/24602-root and
work/7192-root), fragments system/scenes/section-zero/b001-005.json +
b006-010.json:
- ids 239/239 unique (b001-005), 27/27 unique (b006-010)
- transformer-containing ids: 0 in both fragments
- old ids b8-transformer / transformer-warm / handoff-transformer /
  crt-screen-the-transformer: count 0 each
- new ids b007-sign-language-models / b007-sign-warm /
  b007-sign-handoff / crt-screen-language-models: count 1 each
- sign node asset upright-language-models; warm asset
  upright-language-models-warm
- residual 'transformer' mentions are prose only: b001-005 why-text 2,
  b006-010 rejected-take note 4 (APPLY was ids-only, why-prose left)
Frame 29.5 s = p10 (groundtruth/v1/INDEX.csv: p10 frame 885 @29.5 s).
Existing staged render scratch/7175/00885.png @29.50 vs
groundtruth/v1/p10.jpg: meanabs 2.295 (0.900%), px>32 0.0012%
(VERIFY.md row 7175). Eyeball p10 + 00885: rear-bench sign reads
LANGUAGE MODELS, bulb lit on CRT, WORDS + "1, 2, 3..." on table.
Picture identity across the rename: 76/76 frames 27.5-30.0 s
pixel-equal (7192 check, plans/jobs/ctx/7192.md RESULT).
No -R redo minted.

## STATS
STATS new_items=1 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
- 0 transformer ids, 4/4 new sign ids present once (work/8464-root b001-005+b006-010 grep, 239+27 ids unique)
- p10@29.50 sign reads LANGUAGE MODELS, diff 0.900% (scratch/7175/00885.png vs groundtruth/v1/p10.jpg, VERIFY row 7175)
- APPLY 7192 done effective yes, landed 8cf506d, identity 76/76 (plans/jobs/ctx/7192.md)
