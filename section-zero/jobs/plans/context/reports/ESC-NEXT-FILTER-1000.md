# ESC-NEXT-FILTER-1000 — report (row 48199, dispatcher, 2026-12-14 10:05 EST)

## STATS
- files changed: plans/context/noema_next.py, plans/hq/NOEMA_NEXT.md (regenerated), plans/jobs/ctx/2400.md (dated line), plans/jobs/ctx/48199.md (flip), this report
- NOEMA_NEXT before: 5 rows (2400 frozen #1, GAPCLOSE-EXEC1941-1213-R #2, 6217 NEEDS-STEM #3, 19153/19193 owner:ravi)
- NOEMA_NEXT after: 1 row (48252 ESC-U07-P15-POLISH-1000, B067, owner:noema)
- skipped by generator: frozen B041-B048 non-release 14, GAPCLOSE paused (r-431) 1, JSON-COMPARTMENTS gate 27
- release rows parsed from context/units/unit-04/APPLY_WAVE.md: 53
- json_writes 0, gaps_closed 0, no GitHub calls, live untouched

## CLAIMS
- noema_next.py exclusion() drops B041-B048 rows (incl. ranges) not in the 53 Unit4 release rows; parse failure = empty set = all frozen (fail closed), replacing the blanket unfreeze on unit-04/APPROVED.md existence.
- GAPCLOSE rows excluded while GAPCLOSE_PAUSED_R431 or STRATEGY.json mint_production paused.
- External NEEDS-*/AUD-STEM rows excluded; candidates restricted to owner:noema (lane-only ravi/unclaimed never list).
- 2400 waiting_for freeze stamp present in plans/jobs/ctx/2400.md front matter; dated confirmation line appended; 2400 not claimed, stays pending frozen.
- Runway is 1 row because the JSON-COMPARTMENTS gate excludes LAYER rows and remaining owner:noema pending rows are frozen/paused/external; minting claimable rows is main/liaison work.

consumer-check: python3 plans/context/noema_next.py --self-test -> SELF-TEST PASS (6/6 planted: frozen 2400-like excluded, release 36117 allowed, paused GAPCLOSE-EXEC1941-1213-R excluded, NEEDS-STEM 6217 excluded, owner:ravi excluded, clean B050 allowed; release rows parsed 53); regenerated NOEMA_NEXT grep for 2400/GAPCLOSE-EXEC1941/6217 = 0 matches, sole listed row 48252 owner:noema non-frozen.
