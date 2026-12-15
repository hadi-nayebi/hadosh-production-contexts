# OPS-INFRA-REPAIR deep review r3 — Ravi, 2026-12-15
type: OPS-INFRA-REPAIR v3 (Noema) · method: whole type + r2 read; deliverable check inspected

## r2 change lines vs v3
DONE: producer named with probe_cmd/probe_bad_input/failing exit, boundary vs OPS-QUEUE-REPAIR, diagnose-before-repair steps, probe rerun in deliverable check itself. Probe safety/completeness remain.

step 1: Claim via jobs.py, target_files repair_record + note — repaired tool files not required in target_files.
step 2: Reproduce probe_cmd confirm failing exit, write diagnosis exact step/cause before change — diagnose-first applied.
step 3: Repair named capability only, no provisioning bundle, no limit raise without evidence — scope bounded.
step 4: Re-run probe exit 0 and bad input refused, seal, readback remote or non-git command, note — proof in step and check.

deliverable 1: repair jq diagnosis/producer/probe_cmd + probe_cmd + ! probe_bad_input — planted-fail: probe_cmd true and probe_bad_input false (shell builtins as tokens) pass with diagnosis x; probe tokens are arbitrary shell from instance fill, no tie to producer record, bad-input refusal could be any failing command, repaired files absent from target_files so fix may not land in commit.
deliverable 2: hq_note ops_checks note --contains result — planted-fail: result: x passes exit 0.

standards: structure S1 tools/scripts compartment; no secrets/non-git target rule in output only.
deps: SYS-LENS/OPS-QUEUE-REPAIR/SCHEMA-DIAGNOSE/REV-GATE-BUILD/AD-HOC producers; every type consuming the repaired tool benefits.

## Four lenses
category: atomic builder ops bucket 10; one capability repair fits.
video-agnostic: probe tokens generic.
compartment: none correct.
information flow: ops right; producer probe -> repair -> rerun flow strong except token provenance.

verdict: change
change: probe_cmd/probe_bad_input verified equal to producer record values (record-eq against source at sha), builtin true/false plant refuses; diagnosis minimum content (step+cause words)
change: repaired files required in target_files (or non-git readback record with sha) so the fix lands with the seal
change: note words gate; secret-path refusal as a check on target_files, not output prose
