# OPS-SELF-MAINT deep review r1 — Ravi, 2026-12-15
type: OPS-SELF-MAINT v1 (Noema, written_by Noema, status draft-for-review) · read from fresh git FETCH_HEAD muse/sz-jobs, byte-identical to the local tree
method: whole file read; both deliverable checks run against planted inputs in /tmp/rv-self (a copy of a real root AGENTS.md, scratch JOBS_INST_DIR); RAVI_MISTAKES.md, LESSONS.md and build_shared_instructions.py checked as the real inputs/outputs this type would touch.

## Summary
The job this type names is real and recurring — Hadi 2026-12-14 15:03 ("so the things we are establishing are not forgotten two days from now") and the TLDR consolidation step both depend on it — but the file is the generic ops shell. Nothing checks that a rule landed, that the superseded rule was removed, that the instruction file stayed small enough to be injected whole, or that a repeated mistake became a gate. The deliverable passes when the instruction file is unchanged, and when it gains a rule that contradicts the existing one. It also aims at "memory", which agents may not write.

## Steps
step 1: claim fresh-head first-commit-wins with claimed_by/claimed_at committed before work; correct rule, but no command is named (jobs.py claim) and the root instruction files live outside the git repo, so a first-commit-wins lock in git does not stop two writers editing ~/AGENTS.md at the same time.
step 2: "update instruction/memory from measured runs version" in 7 minutes gives no target layer rule (SOUL principles, IDENTITY ownership, AGENTS conventions, shared instructions, or a cron body), no remove-the-superseded-line rule (Hadi 2026-12-12 01:33: objectively wrong removed everywhere), no archive-before-multi-bullet-rewrite, no rebuild of shared instructions with build_shared_instructions.py, and no gate for a mistake class seen twice; "memory" is wrong because MEMORY.md and the daily memory files are read-only to agents.
step 3: seal final commit, remote readback, one-line inbox note; the files this job edits (~/SOUL.md, ~/IDENTITY.md, ~/AGENTS.md) are not in git, so "remote readback" proves nothing about them; the readback that matters is grep of the new rule present and the old rule absent in the live file, plus the teammate receiving the rule.

## Deliverables (each check actually run)
deliverable 1: `jobs.py check <instance_id> --changed <target> ...` proves file scope only; planted-fail: after/AGENTS.md with a contradicting duplicate "Kill rule" line appended beside the real one and padded from 16,155 to 26,016 bytes with status stamps ("Checked 11:00, census 83/58/54") → `JOBS_INST_DIR=/tmp/rv-self/inst python3 jobs.py check SM-1 --changed AGENTS.md --before-dir before --after-dir after` printed CHECK PASS exit 0 (grep finds 2 Kill-rule lines; the file is now over the ~20 KB injection limit AGENTS.md sets for itself). Second planted-fail: before == after, no change at all → CHECK PASS exit 0. Third: target_files `[/home/hatch/MEMORY.md]`, a file agents must not edit → CHECK PASS exit 0. The non-JSON branch of jobs.py check never looks at content, so this check cannot refuse anything this type does wrong.
deliverable 2: `test -f plans/hq/<lead_inbox>/<instance_id>-submit.md`; planted-fail: a 0-byte note → exit 0. The note is not in target_files, so carrying it in the submit commit makes deliverable 1 refuse "unlisted file touched" (same contradiction shown live for OPS-INFRA-REPAIR, identical shell): no literal instance passes both.

## Standards
standards: standards_groups is [] and nothing is injected. The structure group is the one this job keeps honest: a new Hadi ruling that is a number or a rule for the video belongs in standards (S1-S5 live in STANDARDS.draft.json), not in an instruction file, and the G1 gap (Hadi ruling → standards via OPS-CONDENSE) is the boundary. Name structure so the worker sees where a ruling must go instead of prose.

## Dependencies / producers
deps: ready_when "measured failure" is prose with no type token, so producer_check cannot flag it. Real producers: RAVI_MISTAKES.md ledger rows (class + recurrence count, e.g. M-05 and M-06 still OPEN at 3 recurrences), OPS-CONDENSE (lessons and rulings since last condense), SYS-LENS (a lens finding an instruction cause), REV-SAMPLE review flips naming an instruction gap, and the lead's TLDR consolidation step reading new Hadi messages. ready_when should name one of these DONE @sha plus the exact ruling or mistake id.

## Four lenses
- category: overlaps OPS-CONDENSE, which already lands lessons, standards and type fixes. The boundary needs one line: OPS-CONDENSE changes catalog/standards/lessons; OPS-SELF-MAINT changes a lead's own root instruction layer and cron bodies. And a class seen twice is not this type at all: it becomes a gate row (REV-GATE-BUILD) with a planted test; SELF-MAINT only records the rule pointing at that gate.
- video-agnostic: no video names or numbers — passes; but Context injects "unit transcript/PDF context; Hadi ARC/walkthrough", which this job never needs, and leaves out what it does need: Hadi's messages since the last run, RAVI_MISTAKES.md, LESSONS.md, the target layer file.
- compartment: `compartment: video` is wrong; instruction files are outside the film hierarchy. Use none like every sibling ops type.
- information flow: info_flow ops is right; the missing flow is ruling/mistake → the one layer that must carry it → superseded line removed → shared instructions rebuilt → teammate told the same run. The output "recurrence measure named" is never checked, so the measure can be omitted.

## Other
- role/lane: `role: builder`, side_chats [Learning, Reviews]. Each lead's root files are edited only by that lead with the file edit tool (Ravi's AGENTS.md; same for Noema's), never by a lane worker or scheduled run; role must be lead, and side_chats must be roles, not team lane names.
- ownership: the type must say a lead edits only its own root layer; changes to the other lead's layer are a proposal file (as r-682 did for Noema's split), never a direct edit.
- est 9 / bucket 10 / kill 20 is plausible once step 2 is concrete; the archive and rebuild substeps fit in it.
- review_method "sample 5 claims from report" is generic; the reviewer should grep the live layer for the new rule and the absence of the superseded one, and check file size against the injection limit.

verdict: change
change: deliverable 1 becomes a maint record (ruling or mistake id, target layer, rule added verbatim, line removed verbatim, recurrence measure with its command) checked by a script that greps the live layer for the added line, refuses if the removed line is still present, refuses a duplicate key rule, and refuses AGENTS.md over its size limit or status stamps in SOUL/IDENTITY
change: ready_when names a producing record DONE @sha: RAVI_MISTAKES row, OPS-CONDENSE, SYS-LENS, REV-SAMPLE flip, or a dated Hadi message id; a mistake class at ≥2 recurrences routes to REV-GATE-BUILD instead
change: step 2 split into concrete substeps: pick the one layer; archive before rewriting more than one bullet; add rule with date and Hadi's words; remove superseded line; run build_shared_instructions.py; forward the rule to the teammate in the git inbox
change: drop "memory" from title and step 2 (MEMORY.md and daily memory are read-only to agents; observations go in the report)
change: role lead, edit only own root layer with the file edit tool; other lead's layer = proposal file; side_chats as roles only
change: compartment none; standards_groups [structure]; Context lists Hadi messages since last run, RAVI_MISTAKES.md, LESSONS.md, target layer, and drops transcript/PDF/ARC
change: hq note into target_files with test -s plus non-whitespace grep so both deliverables can pass in one commit
