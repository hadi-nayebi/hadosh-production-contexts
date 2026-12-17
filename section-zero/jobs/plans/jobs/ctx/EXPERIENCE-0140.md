---
id: EXPERIENCE-0140
family: FIX
stage: fix
status: done
owner: ravi
updated: "2026-12-17 01:41 EST"
attempts: 1
consumer: "python3 plans/core/jobs/lessons.py --experience --since 2026-12-17T04:38:00Z"
target_file: plans/core/jobs/lesson_exit_check.py
---

done EXPERIENCE-0140

Hadi 2026-12-17 01:33 asked how many runs generated useful experience (upgrade / minor / feature for later). Experience was unclassified: 0 of 67 accepted reviews since 23:38 wrote a lesson; type-level findings went to asks, none parked in job_types/_later, 2 landed as type upgrades. Now: lesson_exit_check requires one `experience:` line on accept of a picked job (from re: 20261217-0200), lessons.py --experience reports per type, plan/EXPERIENCE_BACKFILL.jsonl backfills since 04:38Z honestly (unknown where the finding was never classified).
