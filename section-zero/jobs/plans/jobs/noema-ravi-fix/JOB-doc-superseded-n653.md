---
id: N-653
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:17 EST"
branch: muse/sz-jobs
---
# N-653 DOC audit superseded-jobs register draft (read-only grep of JOB*.md in ravi-fix/, no project code run)

Method: 555 `JOB*.md` files grepped case-insensitively for superseded/supersedes/retired/status/id terms. Draft only — no existing file edited, no status flipped; Ravi rules each row.

## CLAIMS (3, 0 duplicates)
1. **Supersession exists only in prose, so counts cannot exclude it:** `superseded` in 32/555 files (35 lines), `supersedes` 23 files, but `superseded_by` frontmatter 0, `status:.*superseded` 0, `^superseded`/`^retired` frontmatter 0. Status census: done-unreviewed 511, done 29, done-partial-unreviewed 7, done-partial 3, pending 2, blocked 1, `?` 2. IDs: 552 `id:` lines, 551 unique, duplicate `N-113` in JOB-ctx-w-b049.md + JOB-r021-r022-schema-claim.md. Any dashboard counting files/status therefore counts superseded and retired work as live.
2. **Register draft (schema + seed rows for Ravi to rule, not self-applied):** columns `old_id,old_file,beat,reason(retired|replaced|stale-skip|duplicate-set|id-collision),successor_id_or_none,evidence_file,ruled_by,ruled_at,exclude_from_counts(y/n)`. Seed rows: (a) N-388 + N-406 ending packets — replaced — successor N-488/ARC-END proposal (JOB-doc-ending-packet-n622.md: "already acknowledged superseded"); (b) CTX-W B091 — retired → ness highway b094e–h (JOB-ctx-w-b091-n288.md) and B100/B101/B103/B104 — retired/cut, B102 kept (JOB-ctx-w-b100-n297.md, jobs/B087-107.md:16,53); (c) older unsuffixed CODE B049–B068 set (20 files) vs `-n309..-n328` set — duplicate-set, authoritative set unruled (JOB-doc-code-coverage-n495.md); (d) early `assets-intake/oned/`-absent SKIP docs B005–B008/B049–B067 — stale-skip once primary reachable (JOB-doc-skip-inventory-n375.md, JOB-doc-preflight-n383.md claim 3); (e) `N-113` ×2 — id-collision, one must renumber before either is cited.
3. **Operating rules proposed:** append-only (never delete/rename old file; add `superseded_by:` + `status: superseded` frontmatter only on Ravi ruling, reviewer≠owner); successor required for `replaced`, explicit `none-retired` for retired beats so slots are never refilled; superseded rows excluded from done/plan_ready/effective counts but kept citable as history with successor pointer; new job claiming a beat must grep register first and cite any row it replaces. Until Ravi adopts/rules seed rows: gaps_closed=0, plan_ready no, effective pending-review, never self-review.

STATS: `N-653,ALL,DOC,18:15,18:17,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
