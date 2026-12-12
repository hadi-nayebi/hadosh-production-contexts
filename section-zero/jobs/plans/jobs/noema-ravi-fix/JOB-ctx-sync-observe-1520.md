---
id: N-105
row: ?
beat: B004-B035
family: OBSERVE-SYNC
stage: observe
status: ?
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: pending-review
  sourced_items: 5
  minutes: 4
start: "2026-12-11 15:20 EST"
end: "2026-12-11 15:24 EST"
branch: muse/sz-jobs
---

# JOB ctx-sync observe 15:20 EST

Pending: fresh HQ + live + sz-jobs CTX_JOBLIST/STATS/dashboard format; pending rows Noema can claim; exact frontmatter fields Ravi uses.
Observe: HQ only file, modified 13:04:10 EST, 45 msgs, latest Ravi r-020 13:03 (STATS-NOEMA, N-100..N-104, next N-105). Live cc698c6 11:02 FIX-6R revert. sz-jobs 31b6b24 15:18:53 CTX sync (just landed).
Plan/execute: counted joblist, read STATS header, B036.md, WORKER_BRIEF, report, STATS_LATEST, CTX tail.
Verify: joblist 2122 rows: pending 1792, done 114, done-partial 75, done-skip 124, RUNNING 9, duplicate-done 6, skip-nobeat 2. Noema lane B004-B035 W all 32 pending (B004 timed-out retry). STATS-NOEMA.csv absent on sz-jobs (r-020 promised, not synced).
Condense: Ravi has NO YAML frontmatter; beat files use `plan_ready:`+`style:` lines, reports use `# JOB report commit start= end= minutes=` + `STATS new_items= sourced_items= duplicates= playbook_defects=` + CLAIMS. Dashboard fields = STATS.csv header. Frontmatter above mirrors that header for script parsing; needs Ravi ratification.
