# REV-CHECK-ALL deep review r4 — Ravi, 2026-12-15
type: REV-CHECK-ALL v4
Noema-written per ASSIGNMENT.md row 74 (writer Noema, reviewer Ravi), owner fix n-1821-queueR4 answering r3; claimed tldr1345-rev, every deliverable check run verbatim tokens substituted on good + planted inputs in ~/workspace/scratch/tldr1345-a/REV-CHECK-ALL/ (run_checks.py), real check_all.py --config plans/context/compartments.config.json exit 0, planted 1-finding config (C26 word t1==t0) exit 1

## r3 change lines vs v4
DONE: validators bound to the known re-run set — check requires validators == ["compartments"] and inputs/Start mint rule says invented names refuse; planted invented validator "never-ran" exit 1. check_all rc 0 now requires record total findings 0 — planted 49 findings with repairs ["FAKE-999"] on a clean re-run exit 1, the r3 seal bypass closed. rc 1 requires findings>0 with repairs, and repairs ids are confirmed via jobs.py children whenever findings>0, not only on one branch — planted fake repair on an rc 1 config exit 1. hq_note is container_checks.py note --instance --keys result — planted unbound "x: a b c d e" exit 1, missing result exit 1, good note exit 0.
NOT DONE: exact findings count. n-1821 says it "still needs check_all count output — not invented", but that output exists today: check_all.py prints one JSON finding per line on stdout and --summary adds {"summary": {"findings": N}} on stderr (verified: planted config exit 1, 1 stdout line, summary findings 1). Planted record claiming 49 findings with a real repair child (scratch JOBS_INST_DIR, REPAIR-1 parented to the instance) against that 1-finding re-run exits 0 — count is still trusted, not compared, which is the r3 change line verbatim.

step 1: Claim via jobs.py claim --by <your run id> on fresh head pinning head_sha in the claim commit, moved head re-pins or HELD; sound, though no deliverable re-reads the pinned sha against the live head at seal.
step 2: Run every validator in <validators> at head_sha (compartments via check_all.py --config), record exit and findings, mint repair children on findings>0 listing ids in repairs; with validators pinned to ["compartments"] the minter no longer defines what all means, but findings recorded is still the worker's number, not the re-run's.
step 3: Seal via jobs.py seal --output <validator_record>, hq note with instance/result keys naming validator outcome, both files read back at the new remote head; note binding fixed, readback still named without a command.

deliverable 1: validators jq + check_all re-run + jobs.py children repairs — planted-fail: good zero record on clean re-run exit 0, invented validator exit 1, 49 findings fake repair on clean re-run exit 1, stale head_sha exit 1, findings without repairs exit 1, fake repair on rc 1 config exit 1, zero record on rc 1 config exit 1; but 49 findings with real repair child against a 1-finding re-run exit 0, proving exact count is never compared.
deliverable 2: hq_note container_checks.py note --instance --keys result — planted-fail: good note naming REV-CHECK-ALL-TEST-1 with result exit 0, unbound five-word note exit 1, note without result exit 1, all run.

standards: structure S1 every decision in JSON, S2 audio the only stored time with anchors inside the unit, S3 flat scenes/beats with beat.scene_id — the compartment validator enforces these; visual V6 background belongs to the scene and audio A2 one take per beat are touched by compartment checks; standards_groups [structure, visual, audio] matches, though no standard id is cited in the record.
deps: JSON-CHECK produces each unit verdict DONE at the shared head_sha and ready_when honestly stays HELD on its --unit producer defect (check_all.py requires --config, no --unit flag), so this type cannot mint until that producer can reach DONE; repair children are minted instances confirmed through jobs.py children.

## Four lenses
category: review/readiness atomic reviewer, role and default_lane agree, 9 min bucket 10 kill 20 fits one validator sweep plus repair minting.
video-agnostic: clean; video_config and validators are mint fills, no video or unit names in the type, and the known-set pin is a mechanism rule not a video value.
compartment: video is right for a sweep over every unit file of one video at one head_sha.
information flow: review label right; findings now flow to confirmed repair children on every findings>0 path, but the findings count itself flows from worker assertion into the record without meeting the re-run's own count.

verdict: change
change: deliverable 1 compares exact findings count with the re-run — capture check_all.py stdout finding lines (or --summary findings on stderr) and require record total findings equals that count on both rc 0 and rc 1, so the planted 49-vs-1 record with a real repair child exits 1; the count output already exists, nothing needs inventing
