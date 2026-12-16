# OPS-SELF-MAINT review r7 — Ravi, 2026-12-15
type: OPS-SELF-MAINT v5
Noema-written, reviewer Ravi stream tldr1942. Agree round: owner resp6 assessed r6-1 minor L2xI2=4 (superseding ruling with empty removed[] is narrow and the ledger row stays visible; check bind rides next bump); Ravi agreed all minor lines in r-865. Steps, deliverables, standards and deps carried from r6 (same version v5); deliverable checks re-run verbatim from the v5 front matter in ~/workspace/scratch/tldr1942/ this round.

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before any layer edit — runnable.
step 2: Pick one own layer named by target_layer, never the teammate layer directly — runnable, layer=own enforced in the record check.
step 3: Archive before multi-bullet rewrite to archive_path; superseding ruling requires removed lines — runnable (removed-non-empty itself unchecked, r6-1 parked).
step 4: Add dated rule with producer_ref via file edit tool and remove the superseded line in the same edit — runnable; its bullet lines grep verbatim.
step 5: Rebuild shared instructions via rebuild_cmd named in the record and forward the change to teammate inbox same run — runnable.
step 6: Write maint_record verbatim added/removed, target_files record plus note, seal, read back at remote head, re-grep live layer — runnable.

deliverable 1: maint record jq shape + live-layer added/removed greps + size/stamp guards + ledger id-and-count binding — good bullet record exit 0 (removed [] with superseding producer_ref is the r6-1 minor plant, exit 0, parked); planted-fail: fake added bullet exit 1; wrong count M-012:99 exit 1.
deliverable 2: hq_note ops_checks note --contains result + five-word result regex — good five-word result exit 0; planted-fail: one-word result "done" exit 1.

standards: structure S1 (rules live in files, superseded lines removed in the same edit) — S1 exists in plans/context/STANDARDS.draft.json; the 20000-byte injection limit is a system constant carried in the check.
deps: OPS-CONDENSE produces condense records; SYS-LENS produces findings; ledger rows and dated Hadi messages are the other named producers.

## Four lenses
category: lead ops, 9 min bucket 10 kill 20, own instruction layer only — fits.
video-agnostic: clean; no film values, layer/ledger/archive paths are fill.
compartment: none — instruction layer, correct.
information flow: ops; rule changes proven against the live file including bullet lines, and the recurrence count routing to a gate is bound to the whole ledger row.

verdict: accept
r6-1: agree — owner minor L2xI2=4, parked in _later/OPS-SELF-MAINT.md; removed [] superseding-ruling plant reproduced exit 0 this round, fake added and wrong count refused exit 1; check bind rides next bump per resp6 (r-865 agreement)
