# REV-CHECK-ALL deep review r2 — Ravi, 2026-12-15 (v2)
type: REV-CHECK-ALL v2 (Noema), read from fresh git muse/sz-jobs FETCH_HEAD 69192b78 (local polish copy is still v1) · method: whole file read, every check run verbatim on a real-shape validator record bound to FETCH_HEAD, plus r1 and new planted inputs; the real validator `check_all.py --config plans/context/compartments.config.json` run for comparison (exit 0, 0 findings, 14 units) · evidence: ~/workspace/section-zero/review_evidence/r2/REV-CHECK-ALL/run.sh, ~/workspace/section-zero/review_evidence/r2/REV-CHECK-ALL/results.txt, ~/workspace/section-zero/review_evidence/r2/check_types_v2.txt

## r1 findings, status in v2
- r1 no deliverable holds validator output or failure list → half fixed: deliverable 1 requires head_sha and the exact set of validator names; it never reads an exit code, a finding count or a failure list, and never runs a validator itself.
- r1 deliverable 1 `$BEFORE_DIR/$AFTER_DIR` + `<target>` → fixed: tokens are instance_fill keys.
- r1 ready_when "checkpoint" with no head sha → fixed: "depends_on JSON-CHECK instance DONE at named head sha".
- r1 standards injected but unread → not fixed, and the wrong groups: visual and audio are injected while the validators check structure.
- r1 hq note empty / not in target_files → half fixed: empty exits 1, "." exits 0, note not in target_files.
- r1 claim and readback with no command → not fixed: steps 1 and 3 unchanged.

## Body steps
step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; no jobs.py claim command, and the head sha the validators run on is not pinned at claim, so the head can move between claim and run.
step 2: run all validators, triage failures, mint repair in 7 minutes; "all" is the minted `<validators>` list, so the minter decides what "all" means, and "mint repair" produces instances that no deliverable checks (no `jobs.py children <instance_id>` or repair list), so findings can be triaged into nothing.
step 3: seal final commit, remote readback, one-line inbox note; readback named with no command, note path not in target_files.

## Deliverables (run verbatim, exit codes in results.txt)
deliverable 1: validators `jq -e --arg sha <head_sha> --argjson v <validators> '.head_sha==$sha and ([.results[].name]|sort)==($v|sort)' <validator_record>` — good record with validators shell-quoted exit 0, r1 plants (validator missing, stale sha) exit 1; the same good record with `<validators>` substituted as jobs.py does (str(), unquoted) exits 2 "invalid JSON text passed to --argjson" — planted-fail: a names-only record with no exit code or findings exits 0, and a record with 49 findings, none listed and no repair minted exits 0 — the check never opens a validator output, so "validators to zero" is unproven.
deliverable 2: hq_note `grep -q '[^[:space:]]' …submit.md` — real note exit 0 — planted-fail: a note of "." exits 0, and the note path is not in target_files.

## Readiness and inputs
deps: JSON-CHECK produces the per-unit verdict (v2: verdict file bound to submitted_sha plus `check_all.py --unit <unit_file>`); note JSON-CHECK's `--unit` flag does not exist in check_all.py (it requires `--config`), so its producer check cannot pass as written — REV-CHECK-ALL inherits a producer that cannot reach DONE. JSON-CHECK is per unit while REV-CHECK-ALL runs over every validator, so ready_when should name the set (every unit's JSON-CHECK DONE at the same head sha) or the video config.
standards: injected visual (V6 background belongs to the scene) and audio (A2 one take per beat, pauses as JSON values) are touched by some compartment checks, but the core validators enforce structure — S1 (every decision in JSON), S2 (audio the only stored time, anchors inside the unit), S3 (flat scenes[]/beats[] with beat.scene_id) — and structure is not injected.

## Four lenses
- category: review/readiness, role reviewer is right; default_lane builder contradicts it.
- video-agnostic: clean in text; the validator list is minted per instance, which is fine, but the video config path should be a fill key so the same type runs on the next episode.
- compartment: `none` is wrong; a run over every unit file of one video is `video` compartment.
- information flow: `review` is right and it writes no unit; but the information it should carry forward (findings → repair instances) is not in any deliverable, so the flow stops at the record.

verdict: change
change: deliverable 1 re-runs the validators instead of trusting the record — add `python3 plans/core/compartments/check_all.py --config <video_config>` (exit 0 = zero findings) and require every result to carry `exit` and `findings`, with `findings>0` only when `repairs` lists minted instance ids that `jobs.py children <instance_id>` confirms
change: quote JSON tokens (`--argjson v '<validators>'`) or read them from a file, so a correct record minted by jobs.py exits 0 instead of 2
change: standards_groups [structure, visual, audio] (S1 S2 S3), compartment video, default_lane reviewer, ready_when every unit's JSON-CHECK DONE at one head sha pinned at claim, and the hq note in target_files with a check that refuses "." notes
