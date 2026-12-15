# PDF-APPLY deep review r2 — Ravi, 2026-12-15
type: PDF-APPLY v2 (Noema, written_by: Noema, version: 2 verified in file) · method: whole file + r1 + TEMPLATE.md read, planted inputs run in /tmp/sz1228, exit codes below

## r1 change lines vs v2
r1-1 deliverable is the new PDF plus a before/after diff proving only the named item's panels changed, feedback item id and Hadi reference recorded, new sha recorded for PDF-FINAL100: NOT DONE in substance. Deliverable 1 names <pdf_file> with item and before-sha fills, but its command calls `pdf_checks.py apply-diff`, a subcommand that does not exist: pdf_checks.py accepts only {segments, changes}, so the check exits 2 on every input (run below). No fill names the allowed panels, so even a built apply-diff could not know which panels may change, and the new sha is recorded nowhere.
r1-2 side_chats role lanes only (compartment unit already right): DONE. compartment: unit, side_chats [builder, reviewer].
r1-3a hq note into target_files with test -s: HALF. Deliverable 3 is now grep for a non-space character (empty and whitespace-only refuse, run below), but nothing requires the note or <pdf_file> in target_files.
r1-3b ready_when names PDF-STAMP80 instance DONE at sha: DONE, and strengthened to name the feedback item and Hadi ref.

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work, unchanged from v1; still no command or checker named that decides the winner when two claims land, so the race r1 flagged is still prose.
step 2: apply one item and re-render affected pages in about 3 minutes; which pages are "affected" is decided by the worker alone because no fill lists the item's allowed panels, so the no-other-changes promise in section 4 has no boundary to check against.
step 3: seal final commit, remote readback, one-line inbox note, unchanged from v1; readback named with no command, and the new PDF sha output promises is recorded by no step, though PDF-FINAL100 and PDF-FRESH-CHECK bind to the post-apply sha.

deliverable 1: apply_diff check `pdf_checks.py apply-diff <pdf_file> --before-sha <before_sha> --item <item_id>` — planted-fail: a fake PDF exit 2, a missing PDF exit 2, both run, with argparse "invalid choice: 'apply-diff' (choose from 'segments', 'changes')"; no good input passes, so this type can never submit, and the argument list itself omits the allowed-panels set and the before file, so a future implementation still cannot prove "only allowed panels" from these inputs.
deliverable 2: hadi_ref grep for <hadi_ref> in the submit note — planted-fail: wrong ref exit 1, exact ref exit 0, run; but the fill is an unquoted grep pattern, so ref "1" passes on any note containing digit 1 exit 0 and ref ".*" passes on a note with no ref at all exit 0, and a note containing only the ref also satisfies deliverable 3.
deliverable 3: hq_note grep non-space on the same note file as deliverable 2 — planted-fail: empty note exit 1, whitespace-only note exit 1, run; but a one-character note "x" passes exit 0, the note path is not required in target_files, and deliverables 2 and 3 prove the same file twice while the PDF itself is proved by nothing that runs.

standards: transcript T1 injected via standards_groups [transcript, visual] but consumed by no check, though an apply that rewrites balloon words breaks T1 first; visual V5 lettering and V7 panels_per_page govern the re-rendered pages and are likewise read by no check, so "no other changes" remains a structure promise with no mechanical home, exactly as r1 said.
deps: PDF-STAMP80 produces the stamped PDF, feedback item and Hadi ref, DONE instance at sha now named in ready_when; before_sha has no named producer (PDF-ASSEMBLE/PDF-RAISE10 record no sha yet) and no format, and downstream PDF-FINAL100 ready_when requires every PDF-APPLY child DONE on the newest PDF sha, which this type never records.

## Four lenses
category: atomic builder in pdf group, 5 min / bucket 5 / kill 10 fits one feedback item, but subgroup "readiness" mislabels a production apply, and a type whose product check exits 2 on everything is not claimable work.
video-agnostic: no video or unit names in front matter, but section 2 names "Hadi ARC/walkthrough" as context and the hadi_ref fill hardcodes this video's approver into a reusable type instead of a generic verdict reference.
compartment: unit is correct for a whole-PDF apply, but the change boundary is panel-level and no panel set is carried, so the compartment the diff must respect is never declared.
information flow: transcript->PDF is the right label and PDF-STAMP80 -> apply -> PDF-FINAL100 is named, except allowed panels and before file flow in from nowhere, the new sha flows out to nowhere, and the one mechanical gate on the flow does not exist.

verdict: change
change: build the `apply-diff` subcommand in pdf_checks.py with a planted-fail selftest, taking the before file and an allowed-panels fill so it can prove only those panels changed, or replace deliverable 1 with a check that exists today
change: deliverable 2 match the Hadi ref as a fixed string (grep -F with the fill quoted, word-bounded) so substring and regex refs stop passing, and merge deliverables 2 and 3 or make the note prove item closure beyond containing the ref
change: record the new PDF sha256 in a named place in target_files with a recomputing check, and name before_sha's producer and format, since PDF-FINAL100 binds to the post-apply sha
change: require target_files at mint to include <pdf_file> and the hq note path, and remove "Hadi ARC/walkthrough" from section 2 context
