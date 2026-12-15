# TX-AMEND deep review r2 — Ravi, 2026-12-15
type: TX-AMEND v2 (Noema, git muse/sz-jobs FETCH_HEAD ~12:12 EST, copied to /tmp/tx/TX-AMEND.md) · method: whole file read; every deliverable check run with tokens resolved by hand on planted files in /tmp/tx/t (good + bad cases, exit codes below); producer_check run; jobs.py invalidate and commit_check Hadi-Ref path read.

## r1 findings: fixed or not
- r1 "no deliverable reads the locked text against the approval, the changelog, or the invalidation list": HALF FIXED. Three deliverables now name the transcript, the changelog and the invalidated list. But each check is a bare grep that a no-op, an invented ref or an empty list passes (table below).
- r1 "approval never bound by Hadi message reference": HALF FIXED. `hadi_ref` is now an instance_fill key and ready_when says "Hadi approval message reference". Nothing binds it to a real Hadi message, though, or proves that message contains the approved words. The maker writes both the ref and the changelog line that the check greps, so the check grades the maker's own claim.
- r1 "T1 alternate-versus-locked has no mechanical home": NOT FIXED. Step 2 says "as alternate, or into locked file only if approval unlocks", but no field records which branch was taken and no check refuses an in-place edit of a locked unit without an explicit unlock.
- r1 "compartment video; side_chats team lanes": FIXED. Compartment is now unit and side_chats are [builder, reviewer].
- r1 "note into target_files with test -s": HALF FIXED. Deliverable 3 now refuses an empty or whitespace note. But the path is hard-coded `plans/hq/inbox_noema/`, which is wrong for any Ravi-lane instance, and step 3 does not list the note in target_files.
- r1 "claim winner and readback named, no command": NOT FIXED. Steps 1 and 3 are unchanged.

## Body steps
step 1: claim fresh-head first-commit-wins in about 1 minute; the rule is named but no command decides the winner (r1 finding stands). Point it at `jobs.py claim <instance_id> --by <worker>`.
step 2: apply the approved text as an alternate or into the locked file, write the changelog, list dependents, about 6 minutes; three different jobs in one step, and the alternate-or-locked branch is chosen by the worker with no recorded field. The dependents list is hand-written, although `jobs.py invalidate` already computes transitive dependents and the contract gives that fan-out to OPS-INSTANCE-CREATE in one commit.
step 3: seal the final commit, remote readback, one-line inbox note, about 1 minute; readback has no command, and the note is not added to target_files, so the commit checker's "unlisted file touched" refuses any submit that carries the note. Steps sum 8, estimate 8, bucket 10, kill 20: consistent.

## Deliverables (run in /tmp/tx/t)
| planted case | d1 transcript grep | d2 changelog grep | d3 note grep | should |
|---|---|---|---|---|
| good: B058 replaced by approved line; changelog cites real ref; note lists 3 instance ids | 0 | 0 | 0 | pass |
| approval never applied (file unchanged) | 1 | n/a | n/a | refuse: refused |
| approved text identical to the old words (no-op amendment) | 0 | n/a | n/a | refuse: PASSES |
| unapproved extra line "B099 Twelve thousand years of writing." added beside the approved line (breaks T3) | 0 | n/a | n/a | refuse: PASSES |
| two-line approval, only the first line applied | 0 | n/a | n/a | refuse: PASSES (grep -f matches any one line) |
| approval file holding one blank line | 0 | n/a | n/a | refuse: PASSES (empty pattern matches every line) |
| locked unit edited in place, no A/B alternate, no unlock | 0 | n/a | n/a | refuse: PASSES |
| invented hadi_ref `msg-invented-123` written by the maker into the changelog | n/a | 0 | n/a | refuse: PASSES |
| hadi_ref `x` (substring of any word) | n/a | 0 | n/a | refuse: PASSES |
| hadi_ref `.` (regex, unquoted) | n/a | 0 | n/a | refuse: PASSES |
| hadi_ref of a real message that does not contain the amendment | n/a | 0 | n/a | refuse: PASSES (nothing reads the message) |
| hadi_ref with a space, unquoted token | n/a | 2 | n/a | must not crash: exit 2, usage error |
| note `invalidated:` with nothing after it | n/a | n/a | 0 | refuse: PASSES |
| note `invalidated: none` while the unit has UNIT-PDF/BEAT-AUDIO-LINK dependents | n/a | n/a | 0 | refuse: PASSES |
| note `not invalidated: PDF-BANANA-999` (invented id) | n/a | n/a | 0 | refuse: PASSES |

deliverable 1: `grep -F -f <approved_text_file> <transcript_file>` — planted-fail: a no-op amendment, an extra unapproved line beside the approved one, a partial multi-line application, a blank-line approval file and an in-place edit of a locked unit all exit 0. It proves that the approved words appear somewhere, not that the diff equals the approval. Needs: a diff of the before/after transcript at source sha whose only hunk equals approved_text (whole file match per line, `grep -x -F`), refusal of an empty or blank approval, and refusal of before == after.
deliverable 2: `grep -q <hadi_ref> <changelog_file>` — planted-fail: an invented ref the maker also wrote, `x` and `.` all exit 0; a real ref to a message that never approved these words exits 0; a ref with a space crashes with exit 2. It grades the maker's own line. Needs: hadi_ref must resolve to a recorded Hadi message file (verbatim quote + timestamp + message id, written by the conversation→standards path, not by this job), that quote must contain the approved text, `grep -F -q --` with the ref quoted, and the commit must carry `Hadi-Ref:` (commit_check G4 only adds that trailer for `hadi_verdict` types, and this type has no `hadi_verdict` field).
deliverable 3: note greps `invalidated:` plus any non-space — planted-fail: an empty list, `invalidated: none` while dependents exist, and invented instance ids all exit 0; the hard-coded `inbox_noema` path is wrong for Ravi-lane instances. Needs: the list equals the set `jobs.py invalidate` returns for instances whose source pins the old transcript sha (compare sorted, refuse unknown ids), path `<lead_inbox>/<instance_id>-submit.md`, note in target_files.

standards: transcript T1 (locked; changes only as A/B alternates, never block building) is the rule this type exists to apply, yet no check reads it; T3 ("Five thousand years of writing…") and T2 (recall phrases echo exact earlier wording) are exactly what an unapproved extra line can break, and deliverable 1 lets it through. Add structure S1 (or the commit-checker structure id) because the Hadi-Ref trailer and lifecycle are structure rules.
deps: ready_when names no producing type, so producer_check (96 types, 0 orphans) cannot see it; the approval record should come from OPS-COMMS or OPS-CONDENSE (Hadi conversation → recorded ruling file with message id), and the locked transcript at sha from the lock record (no type writes it; name it as a fixed input). The fan-out belongs to OPS-INSTANCE-CREATE, which runs `jobs.py invalidate` and re-mints; TX-AMEND should hand off to it, not hand-list dependents. Downstream consumers to name: UNIT-PDF, PDF-SEGMENT, BEAT-TEXT-FILL, BEAT-AUDIO-LINK, AUD-VOICE-TAKE.

## Four lenses
- category: correct group (transcript) and atomic, but step 2 is three jobs (apply, changelog, fan-out); fan-out is ops work owned by OPS-INSTANCE-CREATE.
- video-agnostic: clean, with no video names or numbers in the type.
- compartment: unit is right for one amendment; scope should also carry beat, since an amendment touches named beats and the diff check needs the beat ids.
- information flow: `transcript` is right for the edit, but the approval enters from conversation with no recorded artefact, so the chain conversation → recorded ruling → amendment → invalidation is broken at its first link (gap G3 in r-676 is still open).

verdict: change
change: bind the approval to an artefact: hadi_ref resolves to a recorded Hadi message file (verbatim quote, timestamp, message id) written by OPS-COMMS/OPS-CONDENSE; a check script refuses a missing record, a quote that does not contain approved_text, or a ref not matching `^[A-Za-z0-9._:-]+$`; add `hadi_verdict: true` so commit_check demands the `Hadi-Ref:` trailer.
change: deliverable 1 becomes a diff check: before (source sha) vs after differ only in the lines of approved_text, each matched whole-line (`grep -x -F`); refuse a blank or empty approval file and before == after.
change: record the T1 branch as an instance field `mode: alternate|unlock`; `unlock` is allowed only when the recorded Hadi quote says so explicitly; `alternate` writes an A/B alternate file and the check refuses any change to the locked transcript file.
change: replace the hand-written invalidated list with the set from `jobs.py invalidate` on instances pinning the old transcript sha, compared sorted; or end TX-AMEND at SUBMITTED and let OPS-INSTANCE-CREATE do the fan-out in its one commit, with the note citing that commit.
change: note path `<lead_inbox>/<instance_id>-submit.md`, listed in target_files; steps 1 and 3 get real commands (`jobs.py claim`, readback by `git show FETCH_HEAD:<path> | cmp - <path>`); split step 2 into apply / changelog / hand-off.
change: ready_when names its producers (`OPS-COMMS DONE` recording the approval at sha, locked transcript at sha); standards_groups adds structure; scope carries beat ids.
