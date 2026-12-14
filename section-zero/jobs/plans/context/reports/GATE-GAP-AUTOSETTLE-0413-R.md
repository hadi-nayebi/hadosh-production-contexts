# GATE-GAP-AUTOSETTLE-0413-R (row 40171) — --test BEATS isolation + settle-gap writer

STATS: json_writes=0 gaps_closed=0 plan_ready=no; lane_queue.py --test PASS all exit 0 (was exit 1); real settle-gap --dry-run would settle 0.

CLAIMS:
- (1) test() now points BEATS at an empty tmp beats dir for the whole --test (restored after), so planted GAP-B042-FROZEN cannot auto-settle against the real settled B042.md; CLAIMABLE-FROZEN PASS deterministically.
- (2) Named writer: `python3 plans/context/lane_queue.py settle-gap [--dry-run]` / settle_gap_rows() — explicit command only, never in claimable() read path; flock + cache clear, flips pending, not-held, not-frozen auto-settled GAP rows to status: done + settled_by: "gate" + settled_at/updated + body note.
- Planted GAP-SETTLE-WRITER PASS: dry-run stamps nothing (row stays pending), writer ends settled row done + settled_by gate and absent from claimable('context'), live-OPEN GAP row stays pending + claimable.
- Also removed broken duplicate esc_autoclaimable stub (returned None, blocked esc_autoclaim_due in claimable(); ESC-AUTOCLAIM + OVERFLOW-DEADLINE were FAIL at run start) — required for --test PASS all.
- consumer-check: `python3 plans/context/lane_queue.py --test` -> GAP-AUTOSETTLE PASS, GAP-SETTLE-WRITER PASS [39.md] done gate pending, CLAIMABLE-FROZEN PASS, ESC-AUTOCLAIM PASS, OVERFLOW-DEADLINE PASS, OVERFLOW-DEADLINE-CLI PASS, TEST PASS, exit 0.
