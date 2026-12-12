---
id: N-897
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

# N-897 CODE broken-refs RUN (per N-894, scoped check)

Read `JOB-code-brokenrerun-n894.md` first. Note scope honesty:
N-894 planned a gated full re-run over all 1,704 entries in
`patch-broken-refs-n753.json` after Ravi's sync. This run is the
narrower read-only check actually assigned here — `JOB-*.md`
references inside `JOB*.md` files in this directory only. It does
not execute, pass, or close N-894's 1,704-entry re-run, and it
does not check asset/voice refs or Ravi-only voice identity.
No files rewritten/deleted, no git.

## Claims (3)

1. **Exact totals:** Scanned 796 `JOB*.md` files in this
   directory (819 files total in the directory at scan time;
   this N-897 file did not yet exist and is not in the scan).
   458 files contain at least one `JOB-*.md` reference.
   Total reference occurrences: 1,171. Present in this
   directory: 1,161 occurrences. Absent from this directory:
   10 occurrences. Distinct referenced targets: 514, of which
   506 distinct present and 8 distinct missing. 8 scanned files
   contain at least one missing reference.
2. **Top missing targets (all 8 distinct, by occurrence):**
   `JOB-ctx-w-b004-n216.md` ×2, `JOB-ctx-w-b019-n231.md` ×2,
   `JOB-ctx-w-b009-n221.md` ×1, `JOB-ctx-w-b010-n222.md` ×1,
   `JOB-ctx-w-b012-n224.md` ×1, `JOB-dashboard-n233.md` ×1,
   plus 2 placeholder patterns that are not real file targets:
   `JOB-ctx-code-bNNN.md` ×1 and `JOB-ctx-code-bNNN-nNNN.md` ×1
   (both in `JOB-doc-code-recount-n620.md`). Excluding those
   2 placeholders, real missing = 8 occurrences / 6 distinct
   targets. Referencing files: `JOB-ctx-w-b004-n429.md`,
   `JOB-ctx-w-b009-n430.md`, `JOB-ctx-w-b010-n431.md`,
   `JOB-ctx-w-b012-n433.md`, `JOB-ctx-w-b019-n439.md`,
   `JOB-doc-code-recount-n620.md`, `JOB-doc-dupids-n374.md`,
   `JOB-doc-hq-reconcile-n380.md`. Absence here proves only
   absence from this directory, not absence from the shared
   tree elsewhere — targets may live under another path.
3. **Method (reproducible, read-only):** Python 3 over
   `sorted(S.glob("JOB*.md"))` where S is this directory;
   regex `JOB-[A-Za-z0-9._-]+\.md` extracted from each file's
   full text (occurrences counted, duplicates included, no
   sampling); each extracted name tested for exact-name
   membership in the set of filenames present in S. No path
   resolution, no basename search outside S, no edits.

## Blocker / next
Ravi review (reviewer ≠ owner; verified stays 0, gaps_closed 0,
plan_ready no until then). Ravi to confirm whether the 6 real
missing targets exist elsewhere in the shared tree or need
sync/creation, and whether N-894's gated 1,704-entry re-run is
now released — this scoped run is not a substitute for it.
