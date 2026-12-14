# STORY-ORDER-1415
Hadi 2026-12-14 14:15: units approve in story order U6→U14; U7 paused on U6 stamp.

## STATS
hq/LANES.md:1
hq/FOCUS.md:2
hq/BOTTLENECKS.md:1
612:UNIT_APPROVAL_ORDER = ['06', '07', '08', '09', '10', '11', '12', '13', '14']
jobs/ctx/52138.md:2
jobs/ctx/48252.md:2
12

consumer-check: python3 plans/context/lane_queue.py context
# lane context: 7 claimable (showing 7) — order: ESC deadlines, unblocks-most, PDF-approval, T0, tier, OLDEST first (PRIORITY-2222)
   53008  T0  UPDF-U06-V5-CARRY                        → plans/context/units/unit-06/unit-06-storyboard-v5.pdf
   53088  T0  UPDF-U06-V5-NARRATION                    → plans/context/units/unit-06/unit-06-storyboard-v5.pdf
   53129  T0  UPDF-U06-V5-FRESH                        → plans/context/units/unit-06/unit-06-storyboard-v5.pdf

## CLAIMS
- order fixed in LANES/FOCUS/BOTTLENECKS/ALLOCATION/lane_queue/HADI-PDF-STAMP/20435/B107.3
- U7 rows 52138/48252 depends_on HADI-PDF-STAMP unit-06 (SOURCE)
- CARRY_CHECK_U5.md 12 mismatches U6 v4 vs approved U5 v7
- rows 53008/53088/53129 context T0 pending
- Noema r-614 sent 14:26 readback ok
