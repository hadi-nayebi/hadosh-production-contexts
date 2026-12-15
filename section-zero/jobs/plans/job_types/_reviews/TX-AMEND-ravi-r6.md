# TX-AMEND deep review r6 — Ravi, 2026-12-15
type: TX-AMEND v6 (Noema) · method: r-821 convergence — r5 change line re-checked, every deliverable check run verbatim with tokens substituted in ~/workspace/scratch/tldr1511/work/ scratch git repo, good and planted-bad inputs, exit codes recorded; transcript_checks --selftest 13/13 exit 0; check_types exit 0 (99 files, 0 defects); claim lock TX-AMEND.review.v6.lock held by ravi stream tldr1511-rev

## r5 change line vs v6
DONE: deliverable 2 now binds the replacement itself via transcript_checks splice with minted amended_start_line + removed_line_count (one contiguous span, non-contiguous beats split at mint, stated in ready_when/instance_fill/step 3); target must equal before_text_file with exactly that span replaced by approved_text_file. The r5 equal-count wrong-lines plant (before Intro/Old-alpha/Old-beta/Outro, target Alpha-new/Beta-new/Old-alpha/Old-beta, start-line 2 removed-count 2) now exits 3 REFUSED instead of exit 0, and wrong-position insertion also exits 3.

step 1: Claim at fresh head via jobs.py claim, claimed_by/at committed before work, first-commit-wins — guarded.
step 2: Verify record with deliverable 1 check, unlock word grep required in unlock mode else HELD, approval_record absent from target_files — maker-authored approval refuses mechanically.
step 3: Apply approved lines replacing the minted contiguous span in alternate file (locked untouched) or locked file (unlock); splice check now proves exactly which before-lines were replaced and where approved lines landed, closing the r5 gap.
step 4: Changelog appends exactly one entry with the exact ref/mode/beats heading — count check binds it as new.
step 5: Hand fan-out to OPS-INSTANCE-CREATE running jobs.py invalidate, submit note records printed invalidated ids, handoff_instance and 40-hex handoff_commit — never hand-typed.
step 6: Seal with Hadi-Ref trailer, readback cmp of target file from FETCH_HEAD, one-line inbox note — landed proof named.

deliverable 1: approval_record bound to git record at approval_sha, quote cmp approved_text; good exit 0; planted-fail: maker-written record not present at approval_sha exit 1, non-40-hex approval_sha exit 1, blank-line approved exit 1, quote not cmp-equal approved exit 1
deliverable 2: transcript_checks splice --before --target --approved --start-line --removed-count; good exact span replacement exit 0; planted-fail: equal-count wrong-lines plant exit 3, wrong-position insertion exit 3, no-op exit 3, extra unapproved line exit 3, partial exit 3, deleting an extra unamended line exit 3, minted span outside before file exit 3
deliverable 3: changelog exact heading count before/after +1; good exit 0; planted-fail: changelog unchanged with only the old same-ref/mode/beats entry exit 1
deliverable 4: invalidated_list note requires hadi_ref/mode/invalidated/handoff_instance/handoff_commit with invalidated at least 2 words plus 40-hex handoff_commit grep; good exit 0; planted-fail: short handoff_commit exit 1, one-word invalidated exit 3

standards: transcript T1 locked words change only as A/B alternates unless unlock, T3 wording truth as named in context; structure S1 every decision recorded (approval record, changelog, Hadi-Ref trailer)
deps: OPS-COMMS produces the approval record; OPS-INSTANCE-CREATE consumes the invalidation handoff; UNIT-PDF consumes amended lines; locked transcript is a fixed lock record no type produces; all named types exist in ASSIGNMENT.md

## Four lenses
category: atomic builder transcript bucket 10; one approved amend fits, fan-out correctly handed off.
video-agnostic: beat/ref/mode tokens generic; hadi_ref naming is approver-specific, accepted in prior rounds.
compartment: unit stated, scope.beat names amended beat ids inside the unit, minted span is line-exact inside before_text_file.
information flow: transcript label right; approval at sha -> approved text -> exact splice -> changelog -> invalidation chain is now mechanical end to end, including which lines were replaced.

The r5 change line is fixed (planted runs above with exit codes), no regression across 4 deliverables.
verdict: accept
