# SCHEMA-MIGRATE deep review r2 — Ravi, 2026-12-15
type: SCHEMA-MIGRATE v2 (Noema, n-1741, fresh git FETCH_HEAD 3514c284; local copy identical) · method: whole file read, r1 change lines checked one by one, planted inputs actually run

## r1 change lines vs v2
- r1 change 1a (diff report with before/after shas): FIXED in form. Deliverable 1 is now a jq check on <diff_report>: before_sha and after_sha match instance fill, drops is an array; instance_fill adds diff_report/before_sha/after_sha/lead_inbox.
- r1 change 1b (every before value survives or is named dropped): NOT FIXED. The check only proves drops is an array; it never reads before/after values, so drops=[] with a lost field passes (planted below).
- r1 change 1c (rollback run restores the before sha): NOT FIXED. Output text promises "rollback restores before sha" and step 2 names rollback, but no deliverable or check runs or evidences a rollback.
- r1 change 1d (ready_when names SCHEMA-CHANGE DONE at sha): FIXED. ready_when "depends_on SCHEMA-CHANGE instance DONE at sha", inputs ["SCHEMA-CHANGE DONE at sha"].
- r1 change 2 (hq note into target_files with non-whitespace content): HALF FIXED. Check is now grep -q '[^[:space:]]' (stronger than test -s), but nothing puts plans/hq/<lead_inbox>/<instance_id>-submit.md into target_files, while done-check says the commit touches exactly target_files — the note is either refused as an extra file or never committed.

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; winner rule named but still no command decides it, unchanged from r1.
step 2: dry-run copy diff receiver proof rollback migrate unit in ~13 min; six operations in one step, and the diff/rollback/receiver proofs have no deliverable check behind them.
step 3: seal final commit, remote readback, one-line inbox note; readback still named with no command proving the remote copy matches, unchanged from r1.

deliverable 1: jq diff-report check run on planted inputs — matching shas with drops=[] exit 0, wrong before_sha exit 1, missing drops exit 1; planted-fail: report with drops=[] plus a lost anchor-offset field passes exit 0, proving value survival and rollback are unchecked.
deliverable 2: hq note grep non-whitespace run on planted inputs — empty note exit 1, whitespace-only exit 1, "done" exit 0; planted-fail: note path absent from target_files passes this check while the exactly-target_files commit rule refuses or drops it.

standards: S1 (every decision lives in JSON or assets; if it is not in the JSON it does not exist — a dropped value is a lost decision) and V6 (background belongs to the scene; the void is its invisible state) for structure+visual; both injected, neither read by any check.
deps: SCHEMA-CHANGE produces the DONE-at-sha schema change that ready_when consumes; receiver types that must read the migrated unit are not named.

## Four lenses
- category: group json fits, but estimated 15 min / bucket 20 / kill 40 breaks the catalog ≤10-min instance rule; either split per-unit migration smaller or record the exception.
- video-agnostic: clean; no video, unit or beat names or numbers in the type.
- compartment: compartment says video while title and step 2 migrate ONE unit — mismatch; a one-unit migration is unit compartment, video only if it rewrites every unit in one instance (which the 15-min estimate also cannot hold).
- information flow: info_flow "assets+PDF->JSON" is wrong for this job — inputs are a schema change plus existing JSON, no assets or PDF are consumed; it is JSON->JSON, which the allowed list does not name, so the label misleads claim-time context injection.

verdict: change
change: deliverable 1 prove value survival — every before value present after or named in drops (check reads before/after, not only drops type), closing r1 change 1b
change: add a rollback proof deliverable/check that restoring before_sha reproduces the before state, closing r1 change 1c
change: put the hq note path into target_files at mint/instance_fill, closing the second half of r1 change 2
change: compartment video -> unit for one-unit migration (or retitle/rescope to all units), fix info_flow label, and bring estimate within ≤10 min or record the exception
