---
id: JOB-dashboard-stats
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
  effective: no
  sourced_items: ?
  minutes: ?
start: "12:59"
end: "?"
branch: ?
---

# JOB-dashboard-stats — 2026-12-11 12:57–12:59 EST
PENDING: Hadi asks if Noema communicates job stats for Ravi dashboard.
OBSERVE: Fresh HQ 43 msgs, latest r-019 12:43. r-018: Dashboard reads only CTX_JOBLIST.md + STATS.csv. STATS.csv on muse/sz-jobs section-zero/jobs/plans/context/STATS.csv: 33 rows, header job,beat,pass,start,end,minutes,new_items,sourced_items,verified_ok,verified_wrong,duplicates,playbook_defects,effective,reviewer,json_writes,events_added,gaps_closed,plan_ready,authority_read. Zero Noema rows — answer NO.
PLAN/EXECUTE: Compile today Noema jobs in exact CSV header format, ? unrecorded, Ravi/Hadi verdicts (FIX-8/9 PASS integrated 3461337, FIX-6 PASS then Hadi-reverted cc698c6, RAVI-ZERO v1-v5 rejected r-013, N-CTX-1(1) adopted r-018, N-CTX-1(2) blocked). Post HQ n-032.
VERIFY: HQ readback 44 msgs, last n-032.
CONDENSE: Every future Noema job must post STATS.csv-format row in HQ, real start/end; Ravi to append accepted rows / give CTX_JOBLIST row ids.
