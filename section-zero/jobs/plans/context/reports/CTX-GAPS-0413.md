# CTX-GAPS-0413 producer report (row 11622, 2026-12-13 04:23 EST)
STATS: gaps_touched 9 beats 4 counted_closed 2 plan_decides_closed 1 pointers_verified 6 stale_pointer_fixed 1
CLAIMS: B059.1 gaps[0] take + gaps[1] window CLOSED on row 10372 landing; B025 runabout PLAN-decides CLOSED; B019/B059.1-picture/B068.1x3 build-owed pointers verified pending with status-line cites, gaps stay OPEN honestly
- B019 counted 1->1: row 10092 pending plans/jobs/ctx/10092.md:7
- B025 counted 0->0 (uncounted OPEN line closed): assets-intake/twodrev/fabrication/remap/build.py:79, assets-intake/spatial/HANDOFF.md:12
- B059.1 counted 3->1: take polish/work/10372/apply.py:129 window polish/work/10372/apply.py:118; ear row 11562 pending plans/jobs/ctx/11562.md:7; picture pointer fixed 10372 done -> new pending row 11742 LAYER-B059-1-SLOT plans/jobs/ctx/11742.md:7; PDF row 8534 pending plans/jobs/ctx/8534.md:7
- B068.1 counted 3->3: rows 10628/8554 pending plans/jobs/ctx/10628.md:7, plans/jobs/ctx/8554.md:7; stg_win null plans/context/units/unit-07/clock_v1.json:49
- Recount completeness.py --gaps B019 B025 B059.1 B068.1 --fix-fm: 1/0/1/3, B059.1 fm 3->1 fixed
