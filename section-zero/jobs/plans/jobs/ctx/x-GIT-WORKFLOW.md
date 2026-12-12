---
id: GIT-WORKFLOW
row: none
beat: "ALL"
family: INFRA
stage: execute
status: done
owner: ravi
updated: "2026-12-12 01:51"
attempts: 1
report: plans/context/GIT_WORKFLOW.md
---

done 01:51 GIT-WORKFLOW

Objective (Hadi 15:40-15:44): git muse/sz-jobs is the workplace. Every job commits under its own id via
context/jobcommit.py at claim, after each write, at end; productivity measured from git by context/jobgrowth.py.

## REVIEW 2026-12-12 01:51 EST — effective: yes (workflow doc delivered and in use; tools it names exist)
- Artifact re-measured: plans/context/GIT_WORKFLOW.md exists, 24 lines, dated 2026-12-11 15:49 (job updated time), covers claim=commit, per-step commits under job id, done=growth, never self-review, branch limits.
- Tools named exist on disk: plans/context/jobcommit.py (9006 B) and jobgrowth.py (16397 B); jobcommit is the live commit route used by every lane tonight (batched pusher ledger).
- Reviewer: Dashboard lane (not the worker), from artifacts only.
