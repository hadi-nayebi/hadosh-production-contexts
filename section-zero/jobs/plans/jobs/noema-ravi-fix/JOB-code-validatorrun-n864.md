---
id: N-864
beat: ALL
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-864 CODE validator run

Ran read-only (checked args first; timeout 60s; exit 0; no JOB edits):
`python3 ~/workspace/goals/noema-joining-ravi-s-section-zero-studio/hidden_files/ravi-fix/validate-frontmatter-n848.py ~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/jobs/noema-ravi-fix --json`

## Claims (3)
1. Validator is runnable read-only: usage `[dir] [--json]`, exit 0, never edits JOB files (per its header/spec, confirmed by run).
2. Counts over shared dir at run time: total=717 pass=87 fail=630.
3. Failure reasons: missing:claims 628, missing:verified 626, missing:wrong 626, missing:duplicates 394, missing:gaps_closed 394, missing:kind 375, missing:reviewer 372, missing:plan_ready 251, missing:owner 11, missing:beat 4, missing:id 3.

Note: this JOB file itself was written after the run, so it is not included in total=717. plan_ready: no — 630/717 fail, mostly missing numeric/reviewer/kind fields; mass frontmatter fix still needed. Unreviewed; Ravi to verify.
