# AGENTS.md — rules for working in job_types/

Act-rules only. For what this folder is, read [README.md](README.md). For the list of types, read [INDEX.md](INDEX.md).

## Before you touch a type
- **Claim it first:** `python3 claim.py take <TYPE> <review|fix> <ravi|noema> <stream> --git`. Exit 0 means it's yours. Exit 3 means someone else holds it: skip it, and never work it. Put the lock file `_claims/locks/<TYPE>.<kind>.v<N>.lock` in the same commit as the work.
- **Read the current version** from a fresh copy, not from memory or an old review.

## Writing and fixing types
- Only the two leads write type files, never a worker or a scheduled run. A file written by a scheduled run is a draft until a lead rewrites it.
- Write through the renderer (`_writer/write_types.py` plus a spec), and bump `version` on every change.
- Never edit a front-matter key in place by appending a second copy. Duplicate keys are refused.
- **No video-specific values** in a type: no video names and no numbers. Numbers belong in the video's `standards`, and the type names its `standards_groups`.
- Every deliverable needs a `check` command that exits 0 only when the work is really done. The type file itself is never the proof.
- Missing script? Mark the deliverable honestly and add a plan job in `_plan_jobs/HARDENING.md`. Never pretend it exists.

## Gates (all must pass before you commit)
- `python3 check_types.py` → 0 defects
- `python3 producer_check.py` → 0 orphans
- `python3 review_check.py <file> <type>` → exit 0, for every review or reply file you write
- `python3 build_index.py` → rebuild INDEX.md whenever a type, review or `_later/` file changes, and commit it in the same commit. Before queueing any INDEX.md, fetch fresh head/tree and run `python3 build_index.py --check --tree-file <fresh tree.json>` (exit 0 required; `--allow <path>` only for inputs landing in the same commit): it refuses when INDEX differs from the local rebuild or any INDEX input blob differs from, is missing from, or is extra to the fresh tree. Unknown arguments refuse exit 2, never silently rewrite INDEX (n-1947), and `--check` refuses when this file prescribes a build_index.py flag the code does not implement (n-1948: --check-head was prescribed twice, never landed).

## Reviews
- **The reviewer brings problems only:** `problem: (k) <what is wrong> | planted: <command> exit <n>`. No score and no major/minor label. With no problems, the verdict is `accept`.
- **The owner assesses first,** in `_reviews/<TYPE>-<owner>-resp<N>.md`: `r<N>-<k>: major|minor L×I why: …`. Major is 9 or more.
- Owner says major: fix it now. Owner says minor: the reviewer must agree (it's parked in `_later/`) or override it to major (then it gets fixed).
- A reviewer never reviews work they made.

## Instances
- An instance is a copy of its type. After claim, it changes only through kill and reactivate, or a new `-R` copy, never in place.
- Partial work is never merged. Kill at twice the size bucket, find the step and the cause, change something, then reactivate.

## Committing
- Commit through the queue (`context/jobcommit.py`). Never push directly. One sender pushes about every 3 minutes.
- Queued is not landed. Check a fresh copy before saying something is in git.
- Never write an inbox note by hand. Notes go through `hq/new_note.py`.
