# PDF-ASSEMBLE deep review r2 — Ravi, 2026-12-15
type: PDF-ASSEMBLE v2 (Noema, written_by: Noema, version: 2 verified in file) · method: whole file + r1 + TEMPLATE.md read, planted inputs run in /tmp/sz1228, exit codes below

## r1 change lines vs v2
r1-1 deliverable is the assembled PDF checked mechanically (opens, page count, page 1 score/changes/gaps, sha recorded); segments check removed: NOT DONE in substance. The segments check is gone and deliverable 1 names <pdf_file>, but its command calls `pdf_checks.py assembled`, a subcommand that does not exist: pdf_checks.py accepts only {segments, changes}, so the check exits 2 on every input, good or bad (run below). Page 1 and the sha256 have no check at all.
r1-2 side_chats role lanes only (compartment unit already right): DONE. compartment: unit, side_chats [builder, reviewer].
r1-3a hq note into target_files with test -s: HALF. Check is now grep for a non-space character (empty and whitespace-only refuse, run below), but nothing requires the note or <pdf_file> in target_files, so section 4 can pass on a commit omitting both.
r1-3b ready_when names PDF-SEG-IMAGE instances DONE at sha: DONE verbatim ("depends_on PDF-SEG-IMAGE instances DONE at shas for every segment").

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work, unchanged from v1; still no command or checker named that decides the winner when two claims land, so the race r1 flagged is still prose.
step 2: assemble PDF with page 1 score/changes/gaps in about 6 minutes; no input names where score, changes, or gaps come from (inputs list only PDF-SEG-IMAGE instances), so the worker must invent or hunt the page-1 content the output promises.
step 3: seal final commit, remote readback, one-line inbox note, unchanged from v1; readback named with no command, and the PDF sha256 output promises is recorded by no step and checked by no deliverable, though PDF-LEGIBILITY, PDF-FRESH-CHECK and the stamp chain all bind to that sha.

deliverable 1: pdf check `pdf_checks.py assembled <pdf_file> --pages <expected_pages>` — planted-fail: a fake "%PDF-1.4" file exit 2, a non-PDF file exit 2, a missing file exit 2, all run, with argparse "invalid choice: 'assembled' (choose from 'segments', 'changes')"; there is no good input that passes, so this type can never submit, and even with the subcommand built, --pages compares against <expected_pages>, a free fill bound to no panel count or standard, while page 1 score/changes/gaps and sha256 recording stay unchecked.
deliverable 2: hq_note grep non-space — planted-fail: empty note exit 1, whitespace-only note exit 1, run; but a one-character note "x" passes exit 0 and the note path is not required in target_files.

standards: transcript T1 injected via standards_groups [transcript, visual] but consumed by no check; visual V7 panels_per_page=4 is claimed in output ("page count from panels_per_page") yet no fill carries panels_per_page or a panel count, so expected_pages cannot be derived from the standard inside this type and a wrong fill is undetectable.
deps: PDF-SEG-IMAGE produces the segment pages assembled here, DONE instances at shas now named in ready_when; the score/changes/gaps source for page 1 has no producing type named in inputs, and downstream PDF-LEGIBILITY ready_when and PDF-FRESH-CHECK both bind to this PDF at sha, a sha this type never records.

## Four lenses
category: atomic builder in pdf group is right and 8 min / bucket 10 / kill 20 fits the contract, but subgroup "readiness" mislabels the assembly job, and a type whose only product check exits 2 on everything is not claimable work.
video-agnostic: no video or unit names in front matter, but section 2 names "Hadi ARC/walkthrough" as context, this video's story material inside a reusable type.
compartment: unit is correct for assembly and nothing writes below unit depth, but the recorded sha that unit-level consumers bind to has no named home (no status file, no fill, no trailer field beyond Seal-Output).
information flow: transcript->PDF is the right label and PDF-SEG-IMAGE -> PDF -> PDF-LEGIBILITY/PDF-FRESH-CHECK is named, except page-1 content flows in from nowhere and the sha flows out to nowhere, and the one mechanical gate on the flow does not exist.

verdict: change
change: build the `assembled` subcommand in pdf_checks.py with a planted-fail selftest (opens as PDF, page count, page 1 carries score/changes/gaps) or replace deliverable 1 with a check that exists today; a named-but-unbuilt proof command is the r1 defect in new clothes
change: derive expected_pages inside the check from panel count and the injected V7 panels_per_page (STOP if the standard is missing) instead of a free fill, and name the producing input for page-1 score/changes/gaps
change: record the assembled PDF sha256 in a named place (fill or status file in target_files) with a check recomputing it, since PDF-LEGIBILITY and PDF-FRESH-CHECK bind to that sha
change: require target_files at mint to include <pdf_file> and the hq note path, and remove "Hadi ARC/walkthrough" from section 2 context
