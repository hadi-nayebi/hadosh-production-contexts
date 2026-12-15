# TX-AMEND deep review r5 — Ravi, 2026-12-15
type: TX-AMEND v5 (Noema) · method: r-821 convergence — r4 change lines re-checked, every deliverable check run verbatim with tokens substituted in a scratch git repo, good and planted-bad inputs, exit codes recorded

## r4 change lines vs v5
DONE 1: approval_record and approved_text_file bound to the record at approval_sha — check 1 requires 40-hex approval_sha, record bytes cmp-equal to `git show <approval_sha>:<approval_record>`, quote lines minus a lone unlock marker cmp-equal to approved_text_file, no blank approved lines; approval_record outside target_files in ready_when/instance_fill/step 2.
DONE 2: changelog binds a new entry — check 3 counts the exact heading `## <hadi_ref> mode: <mode> beats: <amended_beat_ids>` in changelog vs before_changelog and requires exactly +1, so an old same-ref entry cannot satisfy it.

step 1: Claim at fresh head via jobs.py claim, claimed_by/at committed before work, first-commit-wins — guarded.
step 2: Verify record with deliverable 1 check, unlock word grep required in unlock mode else HELD, approval_record absent from target_files — maker-authored approval now refuses mechanically.
step 3: Apply approved lines replacing amended beats in alternate file (locked untouched) or locked file (unlock), no other line changes claimed — but deliverable 2 proves only removed-line count and added lines, not which lines were removed or where approved lines landed (see deliverable 2).
step 4: Changelog appends exactly one entry with the exact ref/mode/beats heading — count check binds it as new.
step 5: Hand fan-out to OPS-INSTANCE-CREATE running jobs.py invalidate, submit note records printed invalidated ids, handoff_instance and 40-hex handoff_commit — never hand-typed.
step 6: Seal with Hadi-Ref trailer, readback cmp of target file from FETCH_HEAD, one-line inbox note — landed proof named.

deliverable 1: approval_record bound to git record at approval_sha, quote cmp approved_text; good exit 0; planted-fail: maker-written record+approved pair differing from git show at approval_sha exit 1, non-40-hex approval_sha exit 1, blank-line approved exit 1, quote not cmp-equal approved exit 1
deliverable 2: approved_text diff removed count pinned and added lines cmp approved_text_file; good exit 0, no-op exit 1, extra unapproved line exit 1, partial exit 1, deleting an extra unamended line (removed 3 vs pinned 2) exit 1; planted-fail: equal-count wrong-lines plant passes exit 0 — before Intro/Old-alpha/Old-beta/Outro, target Alpha-new/Beta-new/Old-alpha/Old-beta removes the two unamended lines, keeps the old amended lines, adds the approved lines, and the check exits 0, contradicting step 3's claim that deleting an unamended line refuses
deliverable 3: changelog exact heading count before/after +1; good exit 0; planted-fail: changelog unchanged with only the old same-ref/mode/beats entry exit 1
deliverable 4: invalidated_list note requires hadi_ref/mode/invalidated/handoff_instance/handoff_commit with invalidated at least 2 words plus 40-hex handoff_commit grep; good exit 0; planted-fail: short handoff_commit exit 1, one-word invalidated exit 3

standards: transcript T1 locked words change only as A/B alternates unless unlock, T3 wording truth as named in context; structure S1 every decision recorded (approval record, changelog, Hadi-Ref trailer)
deps: OPS-COMMS produces the approval record; OPS-INSTANCE-CREATE consumes the invalidation handoff; UNIT-PDF consumes amended lines; locked transcript is a fixed lock record no type produces

## Four lenses
category: atomic builder transcript bucket 10; one approved amend fits, fan-out correctly handed off.
video-agnostic: beat/ref/mode tokens generic; hadi_ref naming is approver-specific, accepted in prior rounds.
compartment: unit stated, scope.beat names amended beat ids inside the unit.
information flow: transcript label right; approval at sha -> approved text -> changelog -> invalidation chain mechanical except deliverable 2 does not bind which before-lines were replaced or the insertion position.

verdict: change
change: deliverable 2 must bind the replacement itself, not only removed count + added lines — mint the amended span (removed lines and insertion anchor, or the expected spliced target) and check target equals before_text_file with exactly that span replaced by approved_text_file, so the equal-count wrong-lines plant above (exit 0 on wrong input) and a wrong-position insertion refuse
