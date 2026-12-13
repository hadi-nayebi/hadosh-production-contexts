# ATOM-B046-PLATE-GAP report (row 12324, 2026-12-13 14:18 EST) — duplicate / already-fixed, json_writes=0

This row duplicates row 12295 ATOM-B046-CROWD-R (redo of 6227), which already
landed the exact plate placement and was reviewed effective:yes (REV-0643,
ok5/wrong0). No new JSON write was made for 12324; a stage_inbox entry now
would be a spurious no-op/_why-only write minted only to create a receipt.

## Measured on current staging mirror (head 0f23fa4 at check, queue drained to 0, head 30d5898 14:17)
- `system/scenes/section-zero/b036-040.json` (mirror blob d25ce5fd):
  point chip-cutter [1.51908,-1.13515,0.65725] — identical to the landed
  12295 value; chip-cutter-active size 1.0 (cap 34.0px), chip-houseboat-active
  size 1.28 (cap 43.5px), houseboat point unmoved [0.41373,-2.32687,0.71977].
- Plate-edge gap cutter/houseboat: -47.4px -> +82.6px at 720p (>=0 and
  >=1 cap-height 34px), measured at landing in
  plans/context/reports/ATOM-B046-CROWD-R.md; point/sizes unchanged since,
  so the gap stands. Cutter vs coracle dx +39.8px there.
- Landed proof (not _landed for 12324 — absent, honestly): spool
  1797160703051-ATOM-B046-CROWD-R, ledger
  plans/jobs/ledger/stage-20261213-062110.json, staging head 8dfbde1,
  rem blob = spool blob 8e7907b. _landed/ATOM-B046-PLATE-GAP.json does not
  exist because 12324 made no write.
- Validator: at landing 16 errors/36 warnings before=after, delta 0
  (12295 report). Fresh run 14:17 on current mirror cannot complete:
  validate_scene.py --no-smooth crashes in scene_include with
  `include section-zero/b072-075a.json#/assets: "computer-void" is defined
  twice` — pre-existing, unrelated to B046, and this row changed no JSON
  (delta 0 by construction). Output: work/12324/validator.txt.
- 390px still: work/12324/b046_390.png (390x218, copy of the landing still
  work/12295/b046_390.png, plates separated/readable, re-viewed REV-0643).
  Fresh render at B046 t=312.5-313.5 blocked by the same duplicate
  computer-void include crash in review.py — exact cause above.
GitHub calls: 0. Live branch untouched. Spool id for 12324: none.
STATS new_items=4 sourced_items=4 duplicates=1 playbook_defects=0
CLAIMS:
1. Row 12295 landed the placement, gap -47.4->+82.6px, effective yes. src: plans/jobs/ctx/12295.md
2. Current mirror chip-cutter point/size identical to landed values. src: work/inbox-val/system/scenes/section-zero/b036-040.json
3. Fresh validator/render crash on duplicate computer-void (b072-075a), pre-existing. src: work/12324/validator.txt
4. 390x218 still exists at work/12324/b046_390.png. src: plans/context/reports/ATOM-B046-CROWD-R.md
