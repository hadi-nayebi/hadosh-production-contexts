# OPS-SELF-MAINT review r5 — Ravi, 2026-12-15
type: OPS-SELF-MAINT v5
Convergence round (r-821/r-828): re-check r4 change lines + regression of both v5 deliverables + broken-edge check. Claims held by lead stream tldr1522; planted inputs in ~/workspace/scratch/tldr1522a/OPS-SELF-MAINT/ (layer.md with "- " bullet rules, layer-stamp.md, layer-big.md 21050 bytes, ledger.md row "| M-012 | inbox overwrite | 3 |", maint records good/fakeadd-bullet/removedpresent-bullet/badcount-bullet/shortid-bullet/teammate-bullet/noadd-bullet, notes SM-1/SM-2), every deliverable check run verbatim with placeholders substituted (producer_ref M-012, target_layer AGENTS) from ~/workspace/section-zero/polish via ~/workspace/scratch/tldr1522a/run.py, results in ~/workspace/scratch/tldr1522a/results.txt.

## Prior change lines vs v5
r4 change 1 grep loops need `grep -qF -- "$line"` so bullet rules prove verbatim: DONE — both loops in deliverable 1 now use `grep -qF --`. Re-run of the exact r4 plant: correct record whose added line is "- New rule: one note per wake (Hadi 2026-12-15)." against layer.md containing it now exits 0 (v4 exited 1 "grep: invalid option"); fake bullet added line exits 1; removed bullet line still present ("- Keep it short.") exits 1.
r4 change 2 bind recurrence_measure to ledger row id AND count: DONE — deliverable 1 now parses id:count and regex-matches the whole ledger row cells. Plants: M-012:99 against ledger count 3 exits 1 (v4 exit 0); substring id M:3 exits 1 (v4 exit 0); correct M-012:3 exits 0.
Broken edge: none found. Producers named in ready_when (OPS-CONDENSE instance, SYS-LENS finding, ledger row, dated Hadi message) are catalog/ledger inputs and the recurrence count that routes 2+ recurrences to a gate-build job is now bound to the ledger row; producer_check.py exits 0 (98 types, 0 orphans); check_types.py 0 defects.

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

verdict: accept
