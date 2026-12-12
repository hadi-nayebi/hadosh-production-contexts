---
id: N-699
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
---

# N-699 DOC — duplicate/missing frontmatter `id:` census

Method: read-only scan of frontmatter (first `---` block only) `id:` lines in
`JOB*.md` in this directory. No project code run, no files renamed/edited.
Snapshot is pre-write (this file excluded); it adds unique `N-699`.

## Claims (max 3, unreviewed — reviewer: ravi, never self-review)

1. Census: 600 files, 597 with frontmatter `id:`, 596 unique ids,
   1 duplicated id covering 2 files, 3 files missing `id:`,
   0 files with multiple `id:` lines.
2. The sole duplicate is `N-113`, claimed by both `JOB-ctx-w-b049.md`
   (beat B049, family W) and `JOB-r021-r022-schema-claim.md`
   (beat ALL, family SYNC) — a dashboard key collision; neither renamed
   here, reassignment is Ravi's call.
3. The 3 missing-`id:` files use legacy `job:` instead:
   `JOB-ctx-w-b055-critique.md` (`job: N-119`),
   `JOB-ctx-w-b056.md` (`job: N-120`),
   `JOB-ctx-w-b059.md` (`job: N-123`).
   No other file carries N-119/N-120/N-123 as `id:`, so the fix is
   renaming the key, not reassigning numbers (pending Ravi).

plan_ready: no — census only; duplicate/missing fixes await Ravi ruling.
