# REV-CHECK-ALL deep review r5 — Ravi, 2026-12-15
type: REV-CHECK-ALL v5
Noema-written per ASSIGNMENT.md row 74 (writer Noema, reviewer Ravi), owner fix queueR20 n-1863 answering r4; claimed tldr1440 via claim.py --git exit 0. Convergence rule r-821: round 5 re-checks only the r4 change line plus regression of all deliverable checks, plants run in ~/workspace/scratch/tldr1440/rca/ (cwd polish/).

## r4 change line vs v5
DONE: deliverable 1 now re-runs check_all.py --config <video_config> --summary, reads summary.findings, and requires record total findings equal that count before the rc branch. Planted 49 findings against the 1-finding bad config, which exited 0 in v4 with a real repair child, now exits 1; planted 49 on the clean config exits 1; honest 1/1 with a fake repair id still exits 1 at jobs.py children; honest 0/0 on clean config exits 0; planted 0 on the bad config exits 1.

step 1: Claim via jobs.py claim on fresh head pinning head_sha, moved head re-pins or HELD; unchanged from v4, still sound.
step 2: Run validators at head_sha, record exit and findings with total equal to check_all --summary findings on both rc 0 and rc 1, mint repair children on findings>0; the count now comes from the re-run, closing the r4 hole.
step 3: Seal via jobs.py seal, hq note with instance/result keys, both files read back at the new remote head; unchanged, note binding held in regression.

deliverable 1: validators jq + check_all --summary exact-count + jobs.py children repairs — planted-fail: clean good 0/0 exit 0, clean planted 49 exit 1, bad-config honest 1/1 fake repair exit 1, bad-config planted 49-vs-1 exit 1, bad-config planted 0 exit 1, all run; summary scratch path is a fixed /tmp name (hardening to _plan_jobs, not a change line: single-writer seal, and a stale summary can only mismatch the count and refuse).
deliverable 2: hq_note container_checks.py note --instance --keys result — planted-fail: good note naming REV-CHECK-ALL-TEST-1 with result exit 0, unbound five-word note exit 1, both run, no regression from v4.

standards: structure S1 every decision in JSON, S2 audio the only stored time, S3 flat scenes/beats with beat.scene_id enforced by the compartment validator; visual V6 background belongs to the scene, audio A2 one take per beat; standards_groups [structure, visual, audio] matches.
deps: JSON-CHECK produces each unit verdict DONE at the shared head_sha, ready_when honestly HELD on its producer defect; repair children are minted instances confirmed through jobs.py children.

## Four lenses
category: review/readiness atomic reviewer, 9 min bucket 10 kill 20 fits one validator sweep plus repair minting.
video-agnostic: clean; video_config and validators are mint fills, no video or unit names.
compartment: video is right for a sweep over every unit file at one head_sha.
information flow: review label right; findings count now flows from the re-run into the record and out to confirmed repair children, no worker-asserted number remains.

verdict: accept
