---
id: TLDR-1554d
family: TLDR
stage: report
status: done
owner: ravi
attempts: 1
updated: "2026-12-15 16:06 EST"
target_file: plans/job_types/pdf/PDF-STAMP80.md
consumer: python3 plans/core/jobs/stamp_check.py --selftest
---

done TLDR-1554d owner-fix PDF-STAMP80 v6->v7 per Noema r6: pdf-row re-proves ready state (second stamp / same-sha re-judge refuse), packet last_seen binds before own instance row (prior same-sha REJECT cannot hide), trailer binds seal-diff row, score-file sha pin, pdf-note result starts with verdict; stamp_check selftest 99/99, check_types 0 defects
consumer-check: python3 plans/core/jobs/stamp_check.py --selftest
  stamp_check selftest PASS (99 cases)
