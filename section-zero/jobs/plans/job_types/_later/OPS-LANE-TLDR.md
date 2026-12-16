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
