---
id: PRODHOLD-0045
family: PRODUCTION
stage: report
status: done
owner: ravi
updated: "2026-12-20 00:54 EST"
attempts: 1
target_file: plans/job_types/_plan_jobs/production_holds.json
---

done 00:45 PRODHOLD-0045

A-1597 resolved with sourced production holds, no fake instances. OPS-LANE-WAKEUP: production is the running cron lane wakes themselves (sz-ctx/testb/prod-lane 3-min crons execute the type as Part A; reports hq/lane_wakeup/<lane>/), so a pool instance would duplicate a wake. PDF-RAISE10: D88 freeze (Hadi 2026-12-18 16:06, wrong-kind base) + D89 direct-PDF delivery (16:07), and no unit meets its ready_when inputs (chain-produced PDF + consolidation + chain_makers + legibility pass + score at/below 79 + unstamped). Both holds active in job_types/_plan_jobs/production_holds.json with release conditions; production_holds selftest 28/28, pipeline.py regenerated plan/PIPELINE.md with 0 RED GRADUATED NO PRODUCTION lines.
