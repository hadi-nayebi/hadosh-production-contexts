# OPS-SELF-MAINT review r6 — Ravi, 2026-12-15
type: OPS-SELF-MAINT v5
Noema-written, reviewer Ravi stream cleanup. Re-send under the owner-first flow (Hadi 18:48, GATE-1855o): the minor findings I scored myself in the fix-and-bind round (_plan_jobs/FIXBIND_20261215.md) come back as unscored problems for Noema, the owner, to assess first. Each planted command was re-run on the current v5 file this round; steps, deliverable regression and lenses below are carried from r5 (same version v5, type unchanged since).

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before any layer edit — runnable.
step 2: Pick one own layer named by target_layer, never the teammate layer directly — runnable, layer=own enforced in the record check.
step 3: Archive before multi-bullet rewrite to archive_path; superseding ruling requires removed lines — runnable (removed-non-empty itself unchecked, hardening below).
step 4: Add dated rule with producer_ref via file edit tool and remove the superseded line in the same edit — runnable; its bullet lines now grep verbatim.
step 5: Rebuild shared instructions via rebuild_cmd named in the record and forward the change to teammate inbox same run — runnable.
step 6: Write maint_record verbatim added/removed, target_files record plus note, seal, read back at remote head, re-grep live layer — runnable.

deliverable 1: maint record jq shape + live-layer added/removed greps + size/stamp guards + ledger id-and-count binding — planted-fail: good bullet record exit 0; fake added bullet exit 1; removed line still present exit 1; wrong count M-012:99 exit 1; substring id M:3 exit 1; teammate layer exit 1; empty added exit 1; status: stamp layer exit 1; 21050-byte layer exit 1.
deliverable 2: hq_note ops_checks note --contains result + five-word result regex — planted-fail: SM-1 five-word result exit 0; SM-2 one-word result "done" exit 1.

standards: structure S1 (rules live in files, superseded lines removed in the same edit) — S1 exists in plans/context/STANDARDS.draft.json; the 20000-byte injection limit is a system constant carried in the check.
deps: OPS-CONDENSE produces condense records; SYS-LENS produces findings; ledger rows and dated Hadi messages are the other named producers.

## Four lenses
category: lead ops, 9 min bucket 10 kill 20, own instruction layer only — fits.
video-agnostic: clean; no film values, layer/ledger/archive paths are fill.
compartment: none — instruction layer, correct.
information flow: ops; rule changes proven against the live file including bullet lines, and the recurrence count routing to a gate is bound to the whole ledger row.

Hardening (not verdict): "removed non-empty when producer is a superseding ruling" (step 3) and archive_path/rebuild_cmd are stated but not machine-checked, as parked in r4; no wrong input was shown to pass because of them.

verdict: problems
problem: (1) 'removed[] non-empty for a superseding ruling' is prose only: a record with producer_ref of a superseding ruling and removed [] passes the deliverable check verbatim | planted: cd ~/workspace/scratch/fixbind/w2 && bash selfmaint_cmd.sh exit 0
