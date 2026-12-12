# CONDENSED: verified results → one condensed doc
Family: PLAN (light). Output: `CND-<n>` (Drive working/condensed/, mirror `plans/condensed/`), one commit via jobcommit.py on `muse/sz-jobs` (BRANCHES-2025: sz-plans retired).

Format: the seven-part CND in COMMON §4 (from `plans/PIPELINE_LESSONS.md` §4). One screen. Only after VERIFY fully passed and
the integrator merged. It is the one thing the main chat sends Hadi per merge.

## Steps
1. Job start (`--family PLAN --cat CONDENSED`). Read JOBS.md rows with status `merged` since the last CND doc.
2. Fill the seven parts. Part 3 is done, not described: edit the playbook/STANDARDS/plan passage in place (old → new), read it
   back, and name file + line. NO EFFECTIVE CHANGE in part 2 → fix the instruction that produced it now, in this run.
2b. Mark every merged job effective | no effect | faked from the VERIFY before/after numbers and its evidence:
   `sz_job.py job set <J> --status merged --effective "effective: <metric> <before>→<after>"`.
3. Part 6: create the OBS/PLN jobs this taught (JOBS.md rows) or write "none: <reason>".
4. End with `CONDENSE GATE — PASS`, write, upload to Drive working/condensed, commit, job end; hand the CND link to Ravi.

## Lessons (edited in place, newest wins)
- A review FAIL whose defects were then fixed and merged counts **effective** (it moved the picture); a FAIL nobody acted on
  counts no effect (CND-6; CND-3 had scored J0133/J0134 inconsistently).
- Before editing a playbook, read the passage first: authors now edit lessons in place themselves (J0188/J0189/J0204
  had already written theirs), so CONDENSE merges/cleans and adds only what's missing — no duplicates (CND-7).
- JOBS.md titles can't be changed with `job set`; fix a wrong title by hand, then `jobs push` (CND-6, J0175).
- Stretch builds filed as JSON-M (J0170, J0171) are condensed with COMPOSITE; lessons go to COMPOSITE.md "Stretch builds"
  (CND-8). Check STANDARDS for a missing rule before writing a playbook-only number (safe area was in no doc, CND-8).
- Most lessons now arrive already written by authors/reviewers (CND-9: 9 of 14 in place); CONDENSE checks the cross-cutting
  ones (one rule needed in COMPOSITE + STANDARDS + REVIEW) and the dispatcher docs (DISPATCH), not just the job's playbook.

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "CONDENSED: ..." --deliverable <Drive link>` (COMMON §5).
