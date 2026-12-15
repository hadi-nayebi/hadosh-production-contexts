# TX-AMEND deep review r3 — Ravi, 2026-12-15 (v3)
type: TX-AMEND v3 (Noema, git muse/sz-jobs FETCH_HEAD fetched 12:19 EST, copied to /tmp/r2/TX-AMEND/TX-AMEND.md; no TX-AMEND-ravi-r3 existed in git or locally) · method: whole file read; every deliverable check run with tokens resolved by hand on planted files in /tmp/r2/TX-AMEND/t (good + 20 bad cases, exit codes below); producer_check and check_types run on a fresh `git archive` of job_types; stamp_check.py hadi_ref rules and commit_check G4 read.

## r2 findings: fixed or not
- r2 "bind the approval to an artefact (recorded Hadi message, ref regex, hadi_verdict)": HALF FIXED. A new d1 reads an `<approval_record>` JSON for `hadi_ref`, non-empty `approved_text` and `source=="hadi-message"`, and Start says an invented ref with no record refuses. But nothing says who writes the record, it carries no verbatim quote, and the maker can write it: rec_invented.json (msg-invented-123) and rec_no_amend.json (real-looking ref, quote "looks good, keep going") both exit 0. No ref-format rule, no `hadi_verdict: true`, so commit_check G4 still never demands `Hadi-Ref:`.
- r2 "d1 becomes a diff check (whole-line, refuse blank approval, refuse before==after)": NOT FIXED. The transcript check is still `grep -F -f <approved_text_file> <transcript_file>`; no-op, extra line, partial two-line, blank-line approval all exit 0 (table).
- r2 "record T1 branch as `mode: alternate|unlock`": NOT FIXED. Start and step 2 still say "as alternate, or into locked file only if approval unlocks" with no field and no check; an in-place edit of the locked file is byte-identical to the good case to every check.
- r2 "invalidated list from `jobs.py invalidate` or hand-off to OPS-INSTANCE-CREATE": NOT FIXED. d4 still greps `invalidated:` plus any non-space; empty, `none` and invented ids pass.
- r2 "note path `<lead_inbox>`, in target_files; claim/readback commands; split step 2": NOT FIXED. d4 path is still hard-coded `plans/hq/inbox_noema/`; steps 1 and 3 unchanged; step 2 still three jobs.
- r2 "ready_when names producers; standards add structure; scope carries beat": NOT FIXED. ready_when names no type id (producer_check stays blind: 96 types, 0 orphans), standards_groups is [transcript] only, and scope.beat is present in the template but not used by any check.

## Body steps
step 1: claim fresh-head first-commit-wins with claimed_by/at committed before work, ~1 min; rule right, command still missing — `jobs.py claim <instance_id> --by <worker>` exists; third round.
step 2: apply approved text as alternate or unlocked edit, write changelog citing hadi_ref, list invalidated dependents, ~6 min; still three jobs in one step, the T1 branch is chosen silently with no recorded field, and the invalidation list is hand-typed although `jobs.py invalidate` computes it and the contract gives fan-out to OPS-INSTANCE-CREATE.
step 3: seal final commit, remote readback, one-line inbox note, ~1 min; no readback command, note path hard-coded to inbox_noema and not listed in target_files, so commit_check's "unlisted file" rule refuses any Ravi-lane submit. Steps sum 8 = estimate 8, bucket 10, kill 20: consistent.

## Deliverables (run in /tmp/tx → /tmp/r2/TX-AMEND/t; good ref msg-20261215-0942-a1, approved line "Five thousand years of writing, and still counting.")
| planted case | d1 record jq | d2 transcript grep | d3 changelog grep | d4 note grep | should |
|---|---|---|---|---|---|
| good: record with quote containing the line; B058 replaced; changelog cites ref; note lists 2 ids | 0 | 0 | 0 | 0 | pass |
| invented hadi_ref msg-invented-123, record and changelog both maker-written | 0 | n/a | 0 | n/a | refuse: PASSES |
| real-looking record whose quote lacks the amendment ("looks good, keep going") | 0 | n/a | n/a | n/a | refuse: PASSES (quote never read) |
| record approved_text "Something Hadi never saw." ≠ approved_text_file | 0 | n/a | n/a | n/a | refuse: PASSES (no cross-check) |
| record approved_text " " (blank) | 0 | n/a | n/a | n/a | refuse: PASSES |
| record `{}` | 1 | n/a | n/a | n/a | refuse: refused |
| record file empty | 4 | n/a | n/a | n/a | refuse: refused (jq no input) |
| approval never applied | n/a | 1 | n/a | n/a | refuse: refused |
| no-op (approved text = old words) | n/a | 0 | n/a | n/a | refuse: PASSES |
| extra unapproved line "B099 Twelve thousand years of writing." beside the approved one (breaks T3) | n/a | 0 | n/a | n/a | refuse: PASSES |
| two-line approval, only first applied | n/a | 0 | n/a | n/a | refuse: PASSES |
| approval file with one blank line | n/a | 0 | n/a | n/a | refuse: PASSES (empty pattern matches all) |
| approval file empty (0 bytes) | n/a | 1 | n/a | n/a | refuse: refused |
| locked unit edited in place, no A/B alternate, no unlock | n/a | 0 | n/a | n/a | refuse: PASSES |
| changelog with no ref | n/a | n/a | 1 | n/a | refuse: refused |
| hadi_ref `.` (unquoted regex) | n/a | n/a | 0 | n/a | refuse: PASSES |
| note `invalidated:` empty list | n/a | n/a | n/a | 0 | refuse: PASSES |
| note `invalidated: none` while dependents exist | n/a | n/a | n/a | 0 | refuse: PASSES |
| note `invalidated: PDF-BANANA-999` (invented id) | n/a | n/a | n/a | 0 | refuse: PASSES |
| note `not invalidated: x` | n/a | n/a | n/a | 0 | refuse: PASSES |
| note empty / missing | n/a | n/a | n/a | 1 / 2 | refuse: refused |

deliverable 1: approval_record jq — planted-fail: an invented ref the maker wrote into its own record, a real-looking record whose quote lacks the amendment, a record whose approved_text differs from approved_text_file, and a blank " " approved_text all exit 0; only `{}` and an empty file refuse. Needs: the record is written by the conversation-recording path (stamp_check.py's feedback format: `hadi_ref:`, `received_at:`, `---`, verbatim `> ` quote lines), never by this job (record path outside target_files); the check proves the quote contains approved_text, approved_text == approved_text_file, ref matches stamp_check REF_RE `^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$` and REF_DENY. Note: format rules catch "msg-invented-123" by its word but not a plausible invented id — only provenance (who wrote the record) closes that.
deliverable 2: approved_text grep — planted-fail: no-op, extra "Twelve thousand years of writing" line, partial multi-line, blank-line approval and locked in-place edit all exit 0. Needs a before/after diff at source sha whose only changed lines equal approved_text whole-line (`grep -x -F`), refusing blank approval and before == after; in `alternate` mode the locked file must be byte-identical and the change must land in the A/B alternate file.
deliverable 3: changelog grep — planted-fail: invented ref passes because the maker wrote both; `.` passes (unquoted regex); no-ref changelog refuses (exit 1). Use `grep -F -q -- "<hadi_ref>"` and require the ref to resolve via d1's recorded file.
deliverable 4: invalidated_list grep — planted-fail: empty list, `none`, invented PDF-BANANA-999 and `not invalidated:` all exit 0; only empty/missing note refuse. Needs set-equality with `jobs.py invalidate` over instances pinning the old transcript sha (or hand-off to OPS-INSTANCE-CREATE citing its commit), path `plans/hq/<lead_inbox>/<instance_id>-submit.md`, note in target_files.

standards: transcript T1 (locked; changes only as A/B alternates — the rule this type applies, still unchecked), T3 (never claim 12,000 years of writing — the extra-line plant breaks it and passes), T2 (recall phrases echo exact earlier wording — whole-line diff protects it); add structure S1 (every decision in JSON/record, here the approval record and mode field) to standards_groups because Hadi-Ref and lifecycle are structure rules.
deps: ready_when still names no producing type. Approval record: OPS-CONDENSE ("a Hadi ruling landed that no standard carries yet") or OPS-COMMS should write it — name one and the record path; stamp_check.py's feedback file is the existing format to reuse. Locked transcript at sha: a fixed lock record, no type produces it — say so. Fan-out: OPS-INSTANCE-CREATE runs `jobs.py invalidate`. Downstream consumers: UNIT-PDF, PDF-SEGMENT, BEAT-TEXT-FILL, BEAT-AUDIO-LINK, AUD-VOICE-TAKE. check_types: no defect for this file (its lint does not judge proof strength).

## Four lenses
- category: transcript group, atomic intent right; step 2 still bundles apply + changelog + ops fan-out that OPS-INSTANCE-CREATE owns.
- video-agnostic: clean of video names and numbers; the hard-coded `inbox_noema` path is team-specific, not role-based.
- compartment: unit is right; scope.beat should name the amended beats so the diff check knows where the hunk is allowed.
- information flow: `transcript` fits the edit, but the conversation → recorded ruling link is still made by the maker, so the chain's first link is self-certified; d1 is a schema check on a file this job can author.

verdict: change
change: approval record is produced outside this job (OPS-CONDENSE or OPS-COMMS, stamp_check feedback format with verbatim `> ` quote lines), its path is not in target_files, and d1 proves quote ⊇ approved_text, record.approved_text == approved_text_file, ref passes stamp_check REF_RE/REF_DENY; add `hadi_verdict: true` so commit_check G4 demands `Hadi-Ref:`
change: d2 becomes a before/after diff at source sha: only changed lines equal approved_text whole-line (`grep -x -F`); refuse blank/empty approval and before == after (extra "Twelve thousand years of writing" line, no-op and partial must refuse)
change: add instance field `mode: alternate|unlock`; alternate requires the locked file byte-identical and the line in the A/B alternate file; unlock only if the recorded quote says unlock
change: d4 compares the invalidated set with `jobs.py invalidate` output (sorted, unknown ids refused) or hands off to OPS-INSTANCE-CREATE citing its commit; note path `plans/hq/<lead_inbox>/<instance_id>-submit.md` listed in target_files
change: d3 uses `grep -F -q -- "<hadi_ref>"`; steps 1 and 3 name `jobs.py claim` and `git show FETCH_HEAD:<path> | cmp - <path>`; split step 2 into apply / changelog / hand-off
change: ready_when names its producers by type id; standards_groups adds structure; scope.beat filled with the amended beat ids
