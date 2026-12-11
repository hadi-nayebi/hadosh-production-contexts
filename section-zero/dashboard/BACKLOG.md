# Section Zero dashboard — BACKLOG (newest first; [x] = shipped, with date)

## 2026-12-11 15:11 batch (Hadi: "5+ dashboard problems fixed every hour")
### Page (Space) — artifact edit running in parallel, 15:13
- [ ] Job-type view: single vs composite, beat create/update/improve/review, asset, JSON (needs a job-type source; JOB-TYPES.md/COMPOSITE.md rows not yet in any job list)
- [ ] Ghost style: dashed grey bar + "no agent" tag for ghost: true; grey GHOST tile from jobs.ghost_running
- [ ] Version label in header: collector_version + snapshot age ("v9 · 15:15 · 1m ago")
- [ ] Dormant swarm collapse: swarms with done/running/partial all 0 fold into one "N waiting" strip
- [ ] Amber strip for swarm.mismatch and for to == "unlabelled"
### Collector (data) — v9, 15:15
- [x] 2026-12-11 15:15 Runtime timed + logged: runtime_s in snapshot + collector_runs.log (21 s; most is Noema HQ pull + GitHub)
- [x] 2026-12-11 15:15 Noema zeros removed: jobs.noema_rows / noema.joblist_rows = null (CTX_JOBLIST has no Noema rows by design); quality.noema + noema.stats = STATS-NOEMA.csv (5 rows / 5 reviewed / 4 effective)
- [x] 2026-12-11 15:15 Ghost running rows: spawns.sql now also emits running agents' task text (run|id|created|prompt rows); each running_now / lane bar gets ghost true/false/null (null = no fresh agent list or row < 2 min old); jobs.ghost_running count
- [x] 2026-12-11 15:15 effective > done: kept both honest numbers, added swarm.mismatch {joblist_finished, stats_reviewed, stats_effective} when STATS reviewed rows > job-list done+partial (CLK 5 vs 4, HAND 1 vs 0). Matching STATS rows to job-list rows by id is unreliable (retries, renames, CLK-R/R-clock), so flag, don't merge.
- [x] 2026-12-11 15:15 CODE / DOC real labels from playbooks/CTX.md v15; unknown families now "unlabelled", never "?"

## Older open items
- [ ] Per-family unblocked vs blocked (HQ 13:38) — needs dependency data from the Context loop; do not invent
- [ ] Two failed exec results in the skipped-fix builder audit (12:4x) — never explicitly closed
- [ ] Phone check at exactly 412×915 (last two checks were 390 px)
- [ ] Future stretch groups are numeric 5-beat ranges; switch to real talking-point collections when they exist
- [ ] Refresh-job tail timeouts (14:12, 14:27): body proposal to drop extra GitHub spot-check pending Hadi's yes
