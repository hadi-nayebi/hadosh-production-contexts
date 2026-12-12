---
id: JOB-frontmatter-dashboard
row: ?
beat: ?
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: yes
  sourced_items: ?
  minutes: ?
start: "?"
end: "?"
branch: ?
---

# JOB-frontmatter-dashboard
PENDING: YAML frontmatter all JOB-*.md + dashboard_stats.py -> STATS.csv counts.
OBSERVE: 29 JOB docs, dashboard reads STATS.csv, zero Noema rows before n-032.
PLAN: idempotent frontmatter job,agent,beat,pass,status,start,end,minutes,effective,reviewer,branch,base; script parses frontmatter only.
EXECUTE/VERIFY/CONDENSE: see script output; future jobs must carry frontmatter at creation.
EXECUTE: frontmatter added 30/30 JOB-*.md (incl. this doc), dashboard_stats.py written.
VERIFY: jobs=30, done=28 blocked=2, agent noema=30, effective yes=10 no=18 ?=2, running_now=0 max_concurrent=2, STATS-noema.csv generated, grep missing frontmatter=0. Times only from explicit EST stamps, else ?.
CONDENSE: future JOB docs carry frontmatter at creation, status=running while active; run dashboard_stats.py for Ravi dashboard rows/counts.
