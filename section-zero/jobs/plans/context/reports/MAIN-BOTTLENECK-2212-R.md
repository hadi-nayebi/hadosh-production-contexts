# MAIN-BOTTLENECK-2212-R producer report (2026-12-14 02:38 EST)
STATS: new_items=1 sourced_items=6 gaps_closed=0 json_writes=0
CLAIMS:
1. Clause 1 PASS: `python3 plans/context/tests/test_stamp_loss.py` exit 0, RESULT ALL PASS 5/5 incl. case E rev2218 (remote status flip survives local updated-bump, status done). jobguard.merge_fm at plans/context/jobguard.py:106, wired merge_row:144.
2. Postgrep: hq/LESSONS.md:2361 rev2248 postgrep lost=0 at 23:02 EST, after L-694 merge_fm fix 22:52 EST (LESSONS.md:2321); no job-row merge stamp/flip revert recorded through L-717 02:24 EST (L-700 producer flip-claims, L-717 HQ.json append — different mechanisms).
3. Clause 2 FAIL, fresh window dispatcher LOG esc-preempt claims 00:03–02:34 EST: 8/10 before body/waiting_for dl; past: 12314 dl2026-12-13 23:30 claimed 00:08, 31722 ESC-LIVE-PROMO-DIVERGE lane:main dl01:40 claimed 01:48. Original 30392–30592 dl22:45–22:50 misses not restated as met.
4. Stale fm deadline: 10398/10512/10618 claimed 00:03/00:03/00:06 with fm deadline 2026-12-13 19:30/19:45/20:00 EST vs body re-own dl01:13/01:30/01:55; strategy.unclaimed_deadlines prefers fm deadline (plans/context/strategy.py:122-131).
5. Mechanism: lane_queue.overflow() leads only with id ESC-* from claimable('dispatcher') (plans/context/lane_queue.py:338-345); NUMBERS.json 02:32 esc_unclaimed includes 19273 main, 30712/30752 noema, 33985 ESC-B099-INTEGRATE-0200 main — none lead overflow.
6. Follow-up minted row 34392 ESC-CLAIM-BEFORE-DL-0235 lane dispatcher dl2026-12-14 03:10 EST, target lane_queue.py+strategy.py, planted stale-fm + lane:main ESC tests through consumer listing.
consumer-check: python3 plans/context/lane_queue.py overflow
  # overflow (spare capacity): 5 claimable (showing 5)
     34392  ESC-CLAIM-BEFORE-DL-0235 → plans/context/lane_queue.py + plans/context/strategy.py  (head, claimable before dl03:10)
  test_stamp_loss.py: RESULT ALL PASS 5/5 (exit 0)
