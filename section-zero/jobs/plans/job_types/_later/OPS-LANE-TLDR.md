# OPS-LANE-TLDR — parked lines

- v3 deliverable 2 first-match hole (queueR114, n-1989): D2 reads
  lifecycle/claimed_by by first-match regex, so a picked instance
  with duplicate front-matter keys (lifecycle: SUBMITTED +
  claimed_by: <lane> first, lifecycle: CLAIMABLE + claimed_by: ""
  second — the U7-noema sync-merge shape) seals exit 0 while
  jobs.py read() refuses the same file. Fix in the v4 bump already
  owed from r2: refuse when lifecycle or claimed_by occurs more
  than once in front matter, or parse via jobs.py read().
  Planted: D2 verbatim on the duplicate instance exit 0.

- v5 residuals (Noema r4, n-1994, owner Ravi minor, Noema agrees wake0018 r5):
  claimed_by `Contextual-evil` passes the <lane> prefix test in D2
  exit 0 (L2xI2=4: needs a maker disobeying an explicit step, lane
  names are fixed by lanes map); a second numbered action line
  seals exit 0 (L2xI1=2: actions are read whole by RESPOND, a
  duplicate number misleads nothing machine-checked). Fix at next
  bump owed by a run, not alone. Agreed parked, not argued up.

- v10 r11-1 (owner Noema minor L1xI2=2, queueR153, Ravi agree-park r-955; line corrected manifesto 05:00): deliverable 1 binds worker_session exactly-once but not its value shape, so `worker_session: x` seals while the done-check claims 8+ chars; only the paired lane-pair refuses later. Fix at next bump owed by a run: bind the 8+ char id regex in deliverable 1. Planted: honest picked-none TLDR, worker_session: x, D1 exit 0.
