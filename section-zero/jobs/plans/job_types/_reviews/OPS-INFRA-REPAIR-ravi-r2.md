# OPS-INFRA-REPAIR deep review r2 — Ravi, 2026-12-15
type: OPS-INFRA-REPAIR v2 (Noema) · method: whole type + r1 + TEMPLATE.md read; every deliverable check run against planted inputs in /tmp/rv1228, real exit codes below

## r1 change lines vs v2
r1-1 ready_when names producing instance DONE at sha carrying failing probe and exit: HALF. ready_when now says "producing instance DONE at sha with probe command and failing exit recorded" and instance_fill gained probe_cmd, but no producing type is named (SYS-LENS, OPS-QUEUE-REPAIR, SCHEMA-DIAGNOSE, REV-GATE-BUILD, AD-HOC all absent), inputs is only "probe record", and probe_bad_input was not added to instance_fill.
r1-2 new diagnose step before any change, limit-raise only with evidence: NOT DONE. Steps are still claim / one 13-minute provision-or-repair line / seal; no diagnosis step, no exact-step-and-cause requirement, no limit-raise clause in section 6.
r1-3 deliverable 1 repair record checked by re-running probe (exit 0 after, bad input refused): NOT DONE and BROKEN. Deliverable 1 is a jq shape check on <repair_record> that never runs <probe_cmd>, and as written it can never pass a good record: jq pipe precedence makes .diagnosis|length>0 and .probe_exit_after==0 evaluate .probe_exit_after on the diagnosis string, so a fully good record exits 5 (run below).
r1-4 hq note into target_files with non-whitespace: HALF. Grep form is right (run below), note still not required in target_files.
r1-5 split/narrow provisioning vs repair, each step at most 10 own minutes: NOT DONE. Step 2 still bundles "provision worktree spool config or repair; verify claimable" in about 13 minutes, estimated 15 / bucket 20 / kill 40, above the 10-minute atomic norm.
r1-6 compartment none, standards [structure], Context/filter_tags fixed, role: HALF. compartment is now none and side_chats is [builder, reviewer] roles, but standards_groups is still [], section 2 still injects "unit transcript/PDF context; Hadi ARC/walkthrough", filter_tags still carries transcript-or-pdf-ready, and role is still builder.
r1-7 refusal for secret paths and non-git targets without readback: HALF in words only. Output now says "no secrets or non-git targets" but do_not_pick_when does not name it and no check enforces it; a repair record claiming anything passes the shape check (when it does not crash).

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work, unchanged; no command named, so first-commit-wins remains prose a worker can skip.
step 2: provision worktree/spool/config or repair and verify claimable in about 13 minutes bundles two jobs with different inputs and proofs, has no reproduce-then-diagnose order, no probe rerun, and "verify claimable" names no command, so a no-op comment edit satisfies the step as written.
step 3: seal final commit, remote readback, one-line inbox note, unchanged; infra targets often live outside git (crontab, pusher pid, tool path) where git readback proves nothing, and no non-git readback command is required despite output claiming non-git targets are excluded.

deliverable 1: repair jq diagnosis/probe_exit_after/bad_input_refused on <repair_record> — planted-fail: good record {diagnosis:"cause",probe_exit_after:0,bad_input_refused:true} exit 5 "Cannot index string with string probe_exit_after", bad-probe record exit 5, no-bad-input record exit 5, diagnosis-only exit 5, numeric diagnosis exit 5, all run; only empty diagnosis exits 1 cleanly, so the check refuses good work and distinguishes nothing else; even parenthesised it would trust self-reported fields and never execute probe_cmd or a bad input.
deliverable 2: hq_note grep non-space — planted-fail: empty exit 1, whitespace-only exit 1, "x" exit 0, all run; note not required in target_files, and with deliverable 1 unpassable no literal instance can submit at all.

standards: standards_groups is [] so nothing is injected; structure S1 (compiler video-agnostic, a repair may not move a video decision into code) is the standard an infra repair touching compiler/player/pusher must obey, sibling ops types OPS-QUEUE-REPAIR and OPS-CONDENSE both name structure, and r1's request is still unmet.
deps: no producing type is named despite "producing instance" wording; real producers are SYS-LENS, OPS-QUEUE-REPAIR (capability fault outside queue state), SCHEMA-DIAGNOSE, REV-GATE-BUILD and AD-HOC, and downstream every lane depends on the repaired capability yet no type's ready_when names OPS-INFRA-REPAIR DONE, so a broken capability blocks work with no lifecycle path back.

## Four lenses
category: two jobs in one (provisioning pre-dispatch vs repair of a named failing probe) with different triggers and proofs, subgroup "readiness" mislabels both, and 15 estimated minutes breaks the atomic norm the catalog is built on; boundary vs OPS-QUEUE-REPAIR (queue rows) vs this type (tools/scripts/runtime) is still unstated.
video-agnostic: no video names in front matter, but section 2 injects this video's transcript/PDF/ARC context and filter_tags claims transcript-or-pdf-ready for a job that reads neither.
compartment: none is now correct; the real boundary is git vs non-git and secret vs non-secret targets, claimed in output but enforced by no field, refusal or check.
information flow: ops is right; required flow symptom with failing exit -> diagnosis exact step and cause -> change -> same probe exits 0 and bad input still refused is broken at the proof end, because the record is self-reported, the probe is never re-run, and the jq check crashes on good input.

verdict: change
change: fix deliverable 1 jq precedence with parentheses and, decisively, make the check re-run <probe_cmd> requiring exit 0 plus a named probe_bad_input (added to instance_fill) still refused, instead of trusting self-reported probe_exit_after/bad_input_refused fields
change: add a diagnose step (reproduce probe failure, write exact step and cause before any change, limit raise only with evidence real work was running at cutoff) and name producing types in ready_when/inputs
change: split provisioning from repair or narrow to repair with provisioning as a dispatcher probe, each step at most 10 own minutes, and state the OPS-QUEUE-REPAIR boundary in one line
change: enforce no-secrets/non-git in do_not_pick_when and the check (refuse secret-path and outside-git targets unless a non-git readback command is recorded), standards_groups [structure], drop transcript/PDF/ARC and transcript-or-pdf-ready, hq note required in target_files, review_method re-runs probe at before/after sha
