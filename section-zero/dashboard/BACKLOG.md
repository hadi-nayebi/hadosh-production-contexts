# Section Zero dashboard — BACKLOG (newest first; [x] = shipped, with date)

## 2026-12-11 15:46 batch (hourly improve)
### Collector (data) — v10 (committed 1ec1a47) + v10 second batch (this run, 16:0x)
- [x] 2026-12-11 15:46 duplicate-done rows (9) counted as pending — new 'duplicate' bucket in joblist + swarms; matches jobstats.py taxonomy (duplicate 9)
- [x] 2026-12-11 15:46 Noema pending-review rows counted reviewed-not-effective — reviewed = verdict yes/no only; pending_review bucket (STATS-NOEMA 16 rows: 7 reviewed / 4 effective / 9 pending; STATS.csv has 0 pending, unchanged)
- [x] 2026-12-11 15:46 STD / STD-T swarms showed to:'unlabelled' (40 + 17 rows, all pending) — real labels from playbooks/STD.md (STD → beat file STANDARDS; STD-T → STANDARDS TARGETS)
- [x] 2026-12-11 15:46 spawns.sql LEFT JOIN running=1 on an empty 5m window — guard `s.spawn_id IS NOT NULL` (empty-window test: old 1, fixed 0)
- [x] 2026-12-11 15:52 STD time-format change broke origins — STD reviewers write start/end as 'YYYY-MM-DD HH:MM', context loop as 'HH:MM:SS'; origins showed last_activity '2026-' and any dated end counted as last-hour. New hhmmss() normalizer used in stats / swarms / lanes / origins; fam() maps STATS pass 'STD-B001' → 'STD' (was a bogus zero-total 'unlabelled' swarm row)
- [x] 2026-12-11 15:52 STD reviews landed in STATS.csv after all (STD-B001/B002 rows 15:45–15:46) — quality 74 reviewed / 56 effective now matches jobstats.py; the feared job-file-only gap closed by itself
- [x] 2026-12-11 15:57 job files vs view drift now VISIBLE — new jobs.jobfiles from jobstats.py --json (16:04: files total 2213 / done 120 vs view 2208 / 115; lag 5 rows and growing while the ctx loop times out)
- [x] 2026-12-11 16:02 RES (6 rows, resource scout 15:52) and TOOLS (1 row, git-workplace build, done 15:57) swarms labelled — no 'unlabelled' swarm rows remain
- [ ] New families appear faster than labels (STD, RES, TOOLS in one hour) — future: the loop that creates a family registers its from/to (in CTX.md or the job file) and the collector reads the registry instead of a hardcoded list
- [ ] Reviews origin source is stale — new loop sz-reviews-git-memory (Hadi 15:58) writes hidden_files/git-review/ (only gh_commits.py so far, no LOG.md yet); origins still reads plans/review/obs/ (last 08:53) so Reviews will read "silent" even while the new loop works. Switch source once its LOG.md exists
- [ ] Snapshot size watch: 45 KB (v10) → 363 KB (v11, tree panel 209 KB). Pushes every 5 min; if the tree keeps growing, push + render get slow — consider a slim snapshot for the 5-min push
### Page (Space) — v9 live (16:22, verified at 390 px; 412×915 preset unavailable)
- [x] 2026-12-11 16:22 Duplicate tile (new bucket) + Noema "9 pending" display + jobfiles drift footnote — shipped in v9; probe: six Jobs tiles sum to total, pending review 9 shown, footnote live (lag 6 at 16:20)
- [x] 2026-12-11 16:22 By-pass names + SECTION ZERO header no longer wrap; scorer rule under tree score — shipped in v9
- [ ] Versus shows "no data" for Noema jobs-done/running (noema.joblist_rows is null by design — no Noema rows in CTX_JOBLIST) — decide: drop those two rows for Noema, or source them from job files (jobstats owner counts)
- [ ] v5 kept the v4 items? (version label in header — confirmed shown: "v11 · 16:00 EST · 6m ago"; ghost dashed-grey style — code only, no live ghost to verify; dormant-swarm collapse, amber mismatch / amber unlabelled — confirmed present)
- [ ] Phone check at exactly 412×915 — probe presets are 390×844 / 1440×900 only; 390 is narrower/stricter, but no true 412 capture exists yet
- [ ] Job-type view: single vs composite, beat create/update/improve/review, asset, JSON (needs a job-type source; JOB-TYPES.md/COMPOSITE.md rows not yet in any job list)
- [ ] Context space (ctxgraph.py, Hadi 16:05) as a future source — B051–B109 cite only memory notes, 15 ChatGPT packages never cited; dashboard tree covers completeness, not citation sources
- [ ] Collector version numbering: collect.py VERSION is 11 while tree scorer work is called v12 — one numbering for the snapshot header, or the header shows both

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
