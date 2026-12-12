---
id: N-839
beat: ALL
kind: SYNC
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
# N-839 SYNC pushlist update N-826–N-838

Checked: `hidden_files/ravi-fix/` (and recursively `hidden_files/`) by filename `*nNNN*` and frontmatter `id: N-NNN`, 2026-12-11 ~19:33 EST. Supersedes the N-825 pushlist scope for the next shared push. Local-only = FAIL per Hadi; this is prep list only, no push performed here.

## Claims (3)
1. Present 12/13: N-827–N-838 — each exactly one JOB file with matching frontmatter id, status done-unreviewed, verified 0, plan_ready no (N-835–N-838 landed during this check).
2. Missing 1/13 at final re-check: N-826 — no filename match and no `id:` match anywhere under `hidden_files/`. Likely still-running parallel workers; do NOT push placeholders, re-check immediately before batch push.
3. Next shared batch push must include the 12 present JOB files below + this N-839 file, and nothing for N-826 until it lands; no associated non-JOB drafts found for N-827–N-838.

## Exact next-push list (13 files)
```
JOB-doc-captions-n827.md
JOB-review-b036sync-n828.md
JOB-doc-ravi-inputs-n829.md
JOB-doc-b024-n830.md
JOB-review-b033close-n831.md
JOB-sync-hq-n832.md
JOB-review-manifest-n833.md
JOB-code-stats-n834.md
JOB-doc-playeraudit-n835.md
JOB-doc-ending-n836.md
JOB-review-triage-n837.md
JOB-code-broken-n838.md
JOB-sync-pushlist-n839.md
```

## Present detail
| id | file | bytes |
|---|---|---|
| N-827 | JOB-doc-captions-n827.md | 3042 |
| N-828 | JOB-review-b036sync-n828.md | 3751 |
| N-829 | JOB-doc-ravi-inputs-n829.md | 3084 |
| N-830 | JOB-doc-b024-n830.md | 2750 |
| N-831 | JOB-review-b033close-n831.md | 2651 |
| N-832 | JOB-sync-hq-n832.md | 2997 |
| N-833 | JOB-review-manifest-n833.md | 2193 |
| N-834 | JOB-code-stats-n834.md | 2014 |
| N-835 | JOB-doc-playeraudit-n835.md | 4901 |
| N-836 | JOB-doc-ending-n836.md | 3219 |
| N-837 | JOB-review-triage-n837.md | 3682 |
| N-838 | JOB-code-broken-n838.md | 3617 |

## Missing (re-check before push)
N-826

## Blocker / next
Shared push not done in this job — parent/batch pusher to push list above to the shared branch (never `muse/section-zero-polish`, no force-push), then append HQ with commit SHA. Until pushed+HQ, shared status = FAIL/local-only. Ravi review pending; verified 0, plan_ready no.
