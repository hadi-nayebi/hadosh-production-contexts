---
id: N-825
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
# N-825 SYNC shared-push prep list N-813–N-824

Checked: `hidden_files/ravi-fix/` by filename `*nNNN*` and frontmatter `id: N-NNN` in `JOB-*.md`, 2026-12-11 ~19:32 EST. Local-only = FAIL per Hadi; this is prep list only, no push performed here.

## Claims (3)
1. Present 8/12: N-813, N-815, N-817, N-818, N-819, N-820, N-821, N-822 — each exactly one JOB file with matching frontmatter id, status done-unreviewed, verified 0, plan_ready no.
2. Missing 4/12 at check time: N-814, N-816, N-823, N-824 — no filename match and no `id:` match. Likely still-running parallel workers; do NOT push placeholders, re-check before batch push.
3. Batch push to `muse/sz-noema-ctx` must include the 8 present JOB files below + this N-825 file + 2 associated drafts, and nothing for the 4 missing ids until they land.

## Exact batch-push list (11 files)
```
JOB-review-n804-812-n813.md
JOB-code-b036-045-n815.md
JOB-doc-hq-n817.md
HQ-append-n817-draft.md
JOB-code-stats-n818.md
JOB-review-applyorder-n819.md
JOB-code-cap-b015-n820.md
JOB-doc-stats-n821.md
STATS-NOEMA-n821-draft.md
JOB-review-voice-n822.md
JOB-sync-pushlist-n825.md
```

## Present detail
| id | file | bytes |
|---|---|---|
| N-813 | JOB-review-n804-812-n813.md | 2458 |
| N-815 | JOB-code-b036-045-n815.md | 2682 |
| N-817 | JOB-doc-hq-n817.md (+HQ-append-n817-draft.md) | 504 |
| N-818 | JOB-code-stats-n818.md | 1876 |
| N-819 | JOB-review-applyorder-n819.md | 2822 |
| N-820 | JOB-code-cap-b015-n820.md | 2507 |
| N-821 | JOB-doc-stats-n821.md (+STATS-NOEMA-n821-draft.md) | 1198 |
| N-822 | JOB-review-voice-n822.md | 2370 |

## Missing (re-check before push)
N-814, N-816, N-823, N-824

## Blocker / next
Shared push not done in this job — parent/batch pusher to push list above to `muse/sz-noema-ctx` (never `muse/section-zero-polish`, no force-push), then append HQ with commit SHA. Until pushed+HQ, shared status = FAIL/local-only. Ravi review pending; verified 0, plan_ready no.
