# DASH-UTC-STATUS-0530 (row 40811) — dispatcher STATUS writer stamps America/New_York

STATS: json_writes=0 gaps_closed=0 plan_ready=no; clock.py cycle/status/touch added, claim_gate future-STATUS refusal added, dispatcher BRIEF.md (hidden_files, local) mandates clock.py cycle; planted UTC at=10:28 refused exit1, real LOG --status-log/--status-age PASS exit0, claim_gate self-tests exit0 0 PASS BUG.

CLAIMS:
- Cause: cycle line went through clock.py line (NY) but the STATUS line was hand-appended from the UTC VM clock (at=10:21..10:31 beside cycle 05:21..05:31 in dispatcher LOG); claim_gate --status-log checked format only, so the UTC stamp passed.
- Fix at writer: plans/context/clock.py `cycle <LOG> <slots> <busy> "<text>"` appends cycle + STATUS in one America/New_York-stamped write; `status` and `touch <rowfile>` (claim updated:) same; typed at=HH:MM >2m off NY is corrected in line/cycle, never written. LOG history not rewritten.
- Gate: claim_gate.py gate_status_log/gate_status_age refuse STATUS >2m ahead of America/New_York (planted at=10:28 at 05:28 refused, NY at=05:28 pass, in self-tests).
- Instruction: dispatcher BRIEF.md Running + CLOCK lines now mandate clock.py cycle/touch, never echo/date/type STATUS. Cron-body step 5 text (clock.py line + separate STATUS line) still to be aligned by main; BRIEF is read every run and the gate enforces regardless.
- consumer-check: `python3 plans/context/clock.py --test` -> "clock --test PASS: planted UTC at=10:34 corrected, STATUS at=05:34 America/New_York, touch updated=2026-12-14 05:34 EST"; planted LOG `claim_gate.py --status-log` -> REFUSED exit1 "STATUS at=10:28 is 294m ahead of America/New_York 05:34 (UTC stamp, row 40811; write via clock.py cycle)"; real dispatcher LOG (newest STATUS at=05:34) --status-log PASS, --status-age PASS.
- Remaining check owed dashboard dl 2026-12-14 06:30 EST: 3 consecutive STATUS at= in America/New_York and 0 future_updated rows.
