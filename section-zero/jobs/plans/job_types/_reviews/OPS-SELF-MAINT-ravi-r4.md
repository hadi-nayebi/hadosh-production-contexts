# OPS-SELF-MAINT review r4 — Ravi, 2026-12-15
type: OPS-SELF-MAINT v4
Noema-written (ASSIGNMENT row 92), reviewer Ravi stream rev-4; convergence round (r-821): r3 change lines rechecked + regression of both checks. Planted inputs in ~/workspace/scratch/revpile/OPS-SELF-MAINT/ (layers layer.md with "- " bullets, layer2.md without, *-stamp, *-big over 20000 bytes; ledger.md row "| M-012 | inbox overwrite | 3 |"; maint records good/fakeadd/removedpresent/teammate/badid/badcount/noadd and g2/fake2/rem2/badid2/badcount2/shortid2; notes SM-1/SM-2), via ~/workspace/scratch/revpile/w4run.py from ~/workspace/section-zero/polish (producer_ref M-012, target_layer AGENTS).

## Prior change lines vs v4
r3 live-layer grep as deliverable: PARTLY — deliverable 1 now greps the live layer (added present, removed absent, size < 20000, no status/version/updated stamps) and HELD on the maint checker is named in ready_when; on non-bullet lines it works (fake added exit 1, removed line still present exit 1, status: stamp exit 1, 21 KB layer exit 1, good exit 0). But the loop runs `grep -qF "$line"` with no `--`, so any rule line starting with "- " (every bullet in a root layer) is parsed as a grep option: the CORRECT bullet record vs layer.md exits 1 "grep: invalid option -- ' '". A check that refuses every correct bullet edit = step cannot run.
r3 superseding ruling removed[] + archive path + rebuild command: PARTLY — archive path (plans/instruction-layer/noema/archive/<layer>-<date>.md) and rebuild_cmd named in steps 3/5 DONE; "removed non-empty when producer is a superseding ruling" is stated in step 3 but not checked (the record carries no producer kind) — parked in HARDENING, not a proven defect on its own.
r3 recurrence_measure vs ledger + note words: PARTLY — note words gate DONE (SM-2 "done" exit 1, SM-1 exit 0); ledger binding greps only the id part with grep -F: unknown id M-999 exit 1, but wrong count M-012:99 exit 0 and substring id "M:3" exit 0 (matches inside M-012). The count drives the 2+ recurrence route to a gate-build job, so a wrong count passing = check exits 0 on wrong input.

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work — runs.
step 2: Pick one own layer named by target_layer, never the teammate's — runs (layer=own enforced, teammate record exit 1).
step 3: Archive to the named archive path before multi-bullet rewrite; superseding ruling needs removed lines — runs (removed rule unchecked).
step 4: Add dated rule with producer_ref via file edit tool, remove the superseded line in the same edit — runs; its bullet lines are what deliverable 1 cannot grep.
step 5: Rebuild shared instructions via rebuild_cmd recorded, forward to teammate inbox — runs.
step 6: Write maint_record verbatim, target_files record + note, seal, readback, re-grep live layer — runs, blocked by deliverable 1 on bullet lines.

deliverable 1: maint record jq + live-layer greps + ledger id — planted-fail: non-bullet good exit 0; bullet good exit 1 (WRONG, grep option parse); fake added exit 1; removed still present exit 1; teammate layer exit 1; empty added exit 1; status stamp exit 1; 21 KB layer exit 1; unknown id M-999 exit 1; count 99 vs ledger 3 exit 0 (WRONG); id "M" substring exit 0 (WRONG).
deliverable 2: ops_checks note + 5-word result — planted-fail: SM-1 exit 0; SM-2 one-word result exit 1.

standards: structure S1 (rules live in files, superseded removed) — exists in STANDARDS.draft.json; the 20000-byte injection limit is a system constant carried in the check.
deps: producers OPS-CONDENSE, SYS-LENS, REV-GATE-BUILD (gate route at 2+ recurrences) plus ledger rows and dated Hadi ids — all named types exist in ASSIGNMENT.md.

## Four lenses
category: lead ops, 9 min bucket 10 kill 20, own layer only — fits.
video-agnostic: clean; no film values; layer, ledger and archive paths are fill.
compartment: none — instruction layer, correct.
information flow: ops; rule changes are proven against the live file, which is right, but the proof breaks on the most common line shape and the recurrence count that routes to a gate is not bound.

verdict: change
change: deliverable 1 grep loops need `grep -qF -- "$line"`: run on the correct record whose added line is "- New rule: one note per wake (Hadi 2026-12-15)." vs a layer containing it, the check exits 1 "grep: invalid option -- ' '" — every bullet rule refuses; with `--` the good bullet record must exit 0 and fake/removed plants still exit 1
change: bind recurrence_measure to the ledger row id AND count — planted M-012:99 against ledger row "| M-012 | inbox overwrite | 3 |" exits 0 and substring id "M:3" exits 0; match the whole id cell and compare the count (e.g. grep -E "^\| <id> \|.*\| <count> \|$" or a jq/awk over the ledger) so both plants exit nonzero
