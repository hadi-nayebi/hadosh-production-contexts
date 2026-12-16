# TX-AMEND deep review r7 — Ravi, 2026-12-15
type: TX-AMEND v6 (Noema) · method: edge audit (producer hadi_ref binding, downstream transcript-sha consumers, word-onset invalidation) after r6 accept; every deliverable check run verbatim with tokens substituted in ~/workspace/scratch/manifesto2000-w7/ scratch git repo, honest and planted inputs, exit codes recorded; check_types exit 0 (99 files, 0 defects); claim lock TX-AMEND review v6 held by ravi stream manifesto

step 1: Claim at fresh head via jobs.py claim, claimed_by/at committed before work — guarded as in r6.
step 2: Verify approval record against git show at approval_sha, quote lines cmp approved text, unlock word grep instructed in unlock mode — record binding mechanical, unlock binding instruction-only (problem 1).
step 3: Apply approved lines replacing the minted contiguous span, splice check proves exactly which before-lines were replaced — holds, wrong-lines plant still refused.
step 4: Changelog appends exactly one exact ref/mode/beats heading — count check binds it as new.
step 5: Hand fan-out to OPS-INSTANCE-CREATE for invalidation of old-sha consumers — handoff recorded in note, but neither the invalidated list nor the handoff commit is resolved by any check, and no new transcript sha is emitted (problem 2).
step 6: Seal with Hadi-Ref trailer and FETCH_HEAD readback cmp of the target file — landed proof named.

deliverable 1: approval_record bound to git record at approval_sha, hadi_ref exact line, quote cmp approved_text; honest exit 0; planted-fail: mismatched instance hadi_ref vs record grep exit 1, quote not cmp-equal approved exit 1; planted invented plausible ref (msg-20261215-7777) with maker-fabricated record committed as approval_sha passes exit 0 — provenance refusal at review only, as the type itself states in section 4 and review_method, unchanged from r6
deliverable 2: transcript_checks splice --before --target --approved --start-line --removed-count; honest exact span replacement exit 0; planted-fail: equal-count wrong-lines replacement exit 3
deliverable 3: changelog exact heading count before/after +1; honest exit 0; planted-fail: changelog unchanged exit 1
deliverable 4: invalidated_list note requires hadi_ref/mode/invalidated/handoff_instance/handoff_commit, invalidated at least 2 words, 40-hex handoff_commit grep; honest exit 0; planted-fail: short handoff_commit exit 1; but invalidated "none needed" plus all-zero 40-hex handoff_commit in unlock mode passes exit 0 (problem 2)

standards: transcript T1 locked words change only as A/B alternates unless unlock, T3 wording truth; structure S1 every decision recorded (approval record, changelog, Hadi-Ref trailer)
deps: OPS-COMMS produces the approval record; OPS-INSTANCE-CREATE consumes the invalidation handoff and records old/new sha in its minted_record; UNIT-PDF and PDF-SEGMENT pin transcript_sha (blob sha of TRANSCRIPT_LOCKED.md) at mint; BEAT-TEXT-FILL reads locked transcript at sha; AUD-VOICE-TAKE speaks beat.text and AUD-WORD-ONSETS word table must match the locked words, so an unlock amendment strands onsets keyed to the old words unless invalidated; locked transcript original lock has no producing type

## Four lenses
category: atomic builder transcript bucket 10; one approved amend fits, fan-out handed off.
video-agnostic: beat/ref/mode tokens generic; hadi_ref approver naming accepted in prior rounds.
compartment: unit stated, scope.beat names amended beats, minted span line-exact in before_text_file.
information flow: approval at sha -> approved text -> exact splice -> changelog is mechanical; the last edge (new transcript sha -> downstream invalidation) is prose-only: TX-AMEND emits no new transcript sha in any deliverable or required note key, future consumers pin the blob sha themselves at mint (PDF-SEGMENT/UNIT-PDF), but existing consumers pinned to the old sha are covered only by an unverified two-word invalidated field.

problem: (1) EDGE TX-AMEND: mode unlock is bound by no deliverable check — with mode unlock and no unlock word in the recorded quote, deliverable 1 still exits 0 and deliverable 3 binds only the mode string in the changelog heading, so the locked transcript can be overwritten without the recorded unlock the ready_when demands; step 2's grep is instruction-only and no check re-runs it | planted: sed -n 's/^> //p' approval.md | grep -Eqi '\bunlock\b' exit 1 (absent) while deliverable 1 on the same record exit 0
problem: (2) EDGE OPS-INSTANCE-CREATE: invalidation of downstream old-sha consumers (UNIT-PDF/PDF-SEGMENT transcript_sha pins, BEAT-TEXT-FILL beat text, AUD-VOICE-TAKE/AUD-WORD-ONSETS word table for the old words) is unverified — deliverable 4 accepts any two-word invalidated value and any 40-hex handoff_commit without resolving the commit or binding the list to the OPS-INSTANCE-CREATE minted_record old/new sha entries, and TX-AMEND emits no new transcript sha for the reviewer or consumers to pin | planted: note with mode unlock, invalidated "none needed", handoff_commit all zeros passes deliverable 4 exit 0 while git cat-file -e on that commit exit 1

verdict: problems
