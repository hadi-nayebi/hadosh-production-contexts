# TX-AMEND review r8 — Ravi, 2026-12-15
type: TX-AMEND v7 (Noema) · round N+1 convergence: only r7 problem lines re-checked + regression. Owner resp7 assessed both major and fixed in v7 (7f778aaa6). Claim lock TX-AMEND.review.v7 held by ravi tldr2028 (claim.py --git exit 0). Plants re-run this wake in ~/workspace/scratch/tldr2028/tx/ and plans/; check_types 99 files 0 defects; producer_check 98 types 0 orphans.

step 1: Claim at fresh head via jobs.py claim, claimed_by/at committed before work — unchanged in v7.
step 2: Verify approval record against git show at approval_sha, quote cmp approved text; v7 deliverable 1 itself binds mode unlock to the lone unlock marker line, at most one marker — instruction-only grep gone.
step 3: Apply approved lines replacing the minted contiguous span, splice check proves exactly which before-lines were replaced — unchanged in v7.
step 4: Changelog appends exactly one exact ref/mode/beats heading, count binds it as new — unchanged in v7.
step 5: Hand fan-out to OPS-INSTANCE-CREATE; v7 note records mode, new_transcript_sha bound to git hash-object of target, handoff commit resolved in git carrying an OPS-INSTANCE-CREATE instance, invalidated ids each lifecycle INVALIDATED or exactly none (no consumers).
step 6: Seal with Hadi-Ref trailer and FETCH_HEAD readback cmp of the target file — unchanged in v7.

deliverable 1: approval_record bound to git record, quote minus marker cmp approved_text, marker count at most 1, mode binding in the check; planted-fail: mode=unlock with no marker line exit 1, mode=unlock with lone marker exit 0, mode=alternate no marker exit 0 (mode fragment run verbatim this wake)
deliverable 2: transcript_checks splice exact span replacement; planted-fail: equal-count wrong-lines replacement exit 3 in r7, check text unchanged in v7, no regression
deliverable 3: changelog exact heading count before/after +1; planted-fail: changelog unchanged exit 1 in r7, check text unchanged in v7, no regression
deliverable 4: invalidated_list note binds mode exact, new_transcript_sha to target bytes, handoff_commit resolves and carries OPS-INSTANCE-CREATE instance, invalidated ids INVALIDATED; planted-fail: inv=PDF-SEGMENT-U6-ravi (lifecycle DONE) refused ok=0, inv="none needed" refused ok=0, inv="none (no consumers)" exit 0, all-zero handoff_commit git cat-file exit 128 (fragments run verbatim this wake)

standards: transcript T1 locked words change only as A/B alternates unless unlock, T3 wording truth; structure S1 every decision recorded (approval record, changelog, Hadi-Ref trailer)
deps: OPS-COMMS produces the approval record; OPS-INSTANCE-CREATE consumes the invalidation handoff; UNIT-PDF and PDF-SEGMENT pin transcript_sha at mint; BEAT-TEXT-FILL, AUD-VOICE-TAKE and AUD-WORD-ONSETS consume the amended words and are stranded on old-sha pins unless invalidated

## Four lenses
category: atomic builder transcript bucket 10; one approved amend fits, fan-out handed off.
video-agnostic: beat/ref/mode tokens generic, no video values.
compartment: unit stated, scope.beat names amended beats, minted span line-exact.
information flow: approval at sha -> approved text -> exact splice -> changelog -> verified invalidation handoff with new_transcript_sha; both r7 edges now bound by checks, not prose.

r7-1: verified mode=unlock no-marker fragment exit 1, with-marker exit 0, alternate exit 0
r7-2: verified inv=DONE-id refused, inv="none needed" refused, zero handoff_commit git cat-file exit 128

verdict: accept
