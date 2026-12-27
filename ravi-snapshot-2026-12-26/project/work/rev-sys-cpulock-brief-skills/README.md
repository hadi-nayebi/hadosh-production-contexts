# REV-SYS-CPULOCK-BRIEF-SKILLS — verdict: right way

Reviewed SYS-CPULOCK-BRIEF-SKILLS (cpu.lock scope into worker skills, Dec 25 15:01 EST)
against CPULOCK-SCOPE.md, AGENTS.md cpu.lock line, and the live skill text Dec 26.

## Critical list covered
- Real product: live text of all 9 custom skills. Probe (`probe.py`, run under
  render-slot/cpulock) enumerates every cpu.lock/cpulock line: 20 rows, 6 skills
  (probe.log), each consistent with the one home.
- One home: worker_build "Heavy steps" (line 267) carries the measured scope —
  ffmpeg/PNG sweeps/long suites/mutant catalogues through
  `render-slot/cpulock --job <JOB_ID> -- nice -n 15`; jobsdb calls, reads and
  short probes (<~5 s) never take cpu.lock; never wrap kit/ci.py; Blender
  blender.lock only (line 270, later MIGRATE-CALLERS correction of the scope
  doc's Blender-under-cpu.lock proposal, matching AGENTS.md).
- Pointers: worker_research:32, worker_review:179, worker_ops:82 each name
  SYS-CPULOCK-BRIEF-SKILLS and point at the home; no copied rule to drift.
- Known-bads absent live: no superseded "CPU-heavy or writing work" sentence,
  no instruction to wrap kit/ci.py or lock jobsdb, no Blender under cpulock.
  Historical lines (worker_ops:154 CI deadlock, :208 cron bodies listed not
  edited pending Hadi's yes) state the prohibition, not the bad instruction.
- Hostile plants 4/4 refused by name on real copies (inode asserted, scratch
  deleted; plants.log): superseded sentence, wrap-ci, lock-jobsdb,
  Blender-under-cpulock. First plant run exposed two probe regex flaws
  (missing "for", dot in cpu.lock); fixed and re-run, live still PASS.
- Boundary held: skills only; no cron bodies, lock code, kit, pins, manifests
  or delivery touched; nothing in front of Blender.

## Archive (1 row)
worker_publish has no cpu.lock pointer and its bulk-upload line estimates
"cpu.lock queue time for hashing" while worker_build:273 says hashing IO takes
no cpu.lock when no render runs. Dropped: publish was outside this job's
4-skill boundary, the line is estimate prose no consumer reads, and the
hashing rule's home is worker_build. Repeat key: worker_build Heavy steps:
publish skill has no cpu.lock pointer.

## Named limit
The original 15:01 line text was superseded in place by SYS-CPULOCK-PRIORITY,
SYS-CPULOCK-MIGRATE-CALLERS and SKILLS-RIGHT-WAY-AUDIT; this review judges the
live consolidated text against the measured scope, not the Dec 25 15:01 bytes.
