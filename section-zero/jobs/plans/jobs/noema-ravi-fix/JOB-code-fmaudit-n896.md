---
id: N-896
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

# N-896 CODE frontmatter audit (RUN, read-only)

Scope: `S/JOB*.md` where S=`~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/jobs/noema-ravi-fix/`
Note: this file itself was not in the audited set (written after the count).

## Exact counts

Total files: **795** — with frontmatter block: 795, without: 0, complete (all 12 fields): **165**

| field | present | missing |
|---|---|---|
| id | 792 | 3 |
| beat | 791 | 4 |
| kind | 420 | 375 |
| owner | 784 | 11 |
| reviewer | 423 | 372 |
| status | 795 | 0 |
| claims | 167 | 628 |
| verified | 169 | 626 |
| wrong | 169 | 626 |
| duplicates | 401 | 394 |
| gaps_closed | 401 | 394 |
| plan_ready | 544 | 251 |

Missing examples: id — JOB-ctx-w-b055-critique.md, JOB-ctx-w-b056.md, JOB-ctx-w-b059.md; beat — JOB-doc-code-coverage-n495.md, JOB-doc-ravi-census-n497.md, JOB-doc-review-age2-n494.md; owner — JOB-ctx-code-b036-n475.md, JOB-ctx-code-b038-n477.md, JOB-ctx-code-b039-n478.md. Early JOB-B011-015.md etc. lack kind/reviewer/claims/verified/wrong/duplicates/gaps_closed/plan_ready.

## Method / command

Read-only Python: glob `S/JOB*.md`, regex `^---\n(.*?)\n---` (DOTALL) for frontmatter, keys via `^([A-Za-z_]+)\s*:` (MULTILINE), count presence per field over 795 files. No files modified except this report; no git.

## Load-bearing claims (3)

1. Dashboard frontmatter is not script-uniform: only 165/795 (20.8%) carry all 12 required fields, so any dashboard summing claims/verified/wrong silently drops ~79% of jobs.
2. The effectiveness fields are the scarcest: claims present 167/795, verified/wrong 169/795 (missing 628/626/626) — verified/wrong totals cannot be computed corpus-wide from frontmatter alone.
3. Identity/routing is near-complete (status 795/795, id 792, beat 791, owner 784) but reviewer (423) and kind (420) are missing on ~47%, so reviewer≠owner and kind filtering are unenforceable on nearly half the corpus without backfill.
