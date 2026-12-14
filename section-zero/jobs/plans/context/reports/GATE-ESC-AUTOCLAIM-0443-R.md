# GATE-ESC-AUTOCLAIM-0443-R (row 40731) — single autoclaim predicate verified + planted test wired

STATS: json_writes=0 gaps_closed=0 plan_ready=no; lane_queue.py --test PASS all exit 0; ESC-AUTOCLAIM PASS x2 (both planted sets).

CLAIMS:
- Re-measured, not redone blindly: row 40171 worker had already removed the duplicate truncated `esc_autoclaimable` stub (grep esc_autoclaimable = 0). Exactly one autoclaim predicate remains: `esc_autoclaim_due()` (lane_queue.py:307); `claimable('dispatcher')` gates on it once. Pending ESC*/GATE-ESC* within 15m of deadline/past with claimed_by empty is dispatcher-claimable regardless of lane; claimed_by set and dl+60m untouched; no read-path mutation.
- Leftover defect fixed here: `test_esc_autoclaim()` (planted due / claimed / dl+60 three cases) was dead code after `strategy_header`'s return and never ran. Wired into `--test` (`ok &= test_esc_autoclaim()`) and deleted the dead lines.
- consumer-check: `python3 plans/context/lane_queue.py overflow | head` -> `# overflow (spare capacity): 5 claimable + 15 named unclaimable deadline rows` / `40611 ESC-GH-ERRPRINT-0510 [DEADLINE dl05:50 claimable-by-dispatcher]` / `39931 ESC-B026-SHIFT-0430 [DEADLINE dl06:00 claimable-by-dispatcher]`; `python3 plans/context/lane_queue.py --test` -> `ESC-AUTOCLAIM PASS ['ESC-AUTO-DUE']`, `ESC-AUTOCLAIM PASS ['ESC-AUTO-DUE-1']`, `OVERFLOW-DEADLINE PASS`, `TEST PASS`, exit 0.
