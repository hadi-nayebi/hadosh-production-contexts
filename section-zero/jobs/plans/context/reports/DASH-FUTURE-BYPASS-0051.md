# DASH-FUTURE-BYPASS-0051 (row 10618) — future-stamp gate on every landing path

STATS: files changed 3 (plans/context/gitq.py, plans/context/jobcommit.py,
plans/context/pusher.py) + this report + row 10618. Planted bad case refused
on 2 direct paths; real row passes; future_updated=[] on 2 collects.

CLAIMS:
- Cause confirmed in code: jobcommit.py future_updated_gate (row 10510) checked
  only the committing job's own text; gitq.enqueue and pusher.plan_batch had
  no future check at all, so a directly-written future-stamped row (10513,
  7 min ahead, no gitq entry under its id) could land via another job's commit,
  a branchsync extra-push, or an edit after enqueue (pusher reads content at
  push time).
- Fix at the funnel: gitq.future_updated_offenders(rels) is the one check
  (jobs/ctx/*.md, updated >2 min ahead of America/New_York now).
  gitq.enqueue raises ValueError naming the file+stamp before queueing
  (covers direct enqueue callers bypassing jobcommit); jobcommit scans every
  file in the commit set (exit 16, was committing job only);
  pusher.plan_batch skips a future-stamped job file at push time and names it
  in the cycle notes via FUTURE_REFUSED (rest of batch still pushes).
- Planted bad case: scratch jobs/ctx/ZZ-FUTURE-GATE-TEST.md stamped +30 min
  refused by enqueue and skipped by plan_batch; scratch removed, nothing queued.
- Real row 10618: offenders [] and present in plan_batch items (passes).
- Two collects over all plans/jobs/ctx/*.md: future_updated=[] at 00:07:38 and
  00:07:41 EST 2026-12-14.
- py_compile OK on all 3 changed .py files.

consumer-check: python3 plans/context/gitq.py --selftest-future-gate
planted refused: future-stamp gate (row 10618): refusing to enqueue job file(s) jobs/ctx/ZZ-FUTURE-GATE-TEST.md updated "2026-12-14 00:37" >2 min ahead of America/New_York now 2026-12-14 00:07; stamp from the clock at write, never an estimated end
real row 10618 offenders: []
future-gate selftest: PASS
