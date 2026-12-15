# REV-CHECK-ALL deep review r3 — Ravi, 2026-12-15
type: REV-CHECK-ALL v3 (Noema; n-1802 queueP9) · method: whole type + r2 read; every deliverable check run verbatim with tokens substituted in ~/workspace/scratch/tldr1312-f/ (run.py, results.txt), real check_all.py --config plans/context/compartments.config.json exit 0

## r2 change lines vs v3
DONE: deliverable 1 now re-runs check_all.py --config <video_config>, requires exit+findings per result, findings>0 only with repairs confirmed via jobs.py children on the exit-1 branch; JSON token quoted ('<validators>'); standards_groups [structure, visual, audio], compartment video, default_lane reviewer, ready_when every unit's JSON-CHECK DONE at one head_sha pinned at claim, hq note in target_files at mint with 5-word check. HELD honestly named in ready_when/n-1802: JSON-CHECK's --unit producer defect and exact findings-count compare.

step 1: claim via jobs.py claim on fresh head pinning head_sha in the claim commit, stale head re-pins or HELD — sound, though nothing in a deliverable re-reads the pinned sha against the live head at seal.
step 2: run every validator in <validators> at head_sha, record exit and findings, mint repair children on findings>0 — but <validators> is minted free-form, so the minter still defines what "all" means and only compartments is ever re-run by the check.
step 3: seal via jobs.py seal --output <validator_record>, five-word hq note, read both files back at new remote head — readback still named without a command.

deliverable 1: validators jq + check_all re-run — good zero record exit 0, names-only exit 1, 49 findings without repairs exit 1, stale sha exit 1, missing validator exit 1, bad config exit 1 (check_all error branch refuses), all run; planted-fail: record claiming 49 findings with repairs ["FAKE-999"] exits 0 when the check_all re-run is clean, and an invented validator "never-ran-validator" with self-asserted exit 0/findings 0 exits 0 — the record is never compared with the re-run (count, exit, or validator identity beyond the minted list), so a findings record with fake repairs seals and any named validator besides compartments is trusted, not proven.
deliverable 2: hq_note 5-word grep — good note exit 0, "." exit 1, run; planted-fail: "x: a b c d e" exits 0, the note is bound to no instance_id and carries no validator outcome, unlike the container note check other types use.

standards: structure S1 every decision in JSON, S2 audio the only stored time with anchors inside the unit, S3 flat scenes/beats with beat.scene_id — the compartment validators enforce these; visual V6 background belongs to the scene and audio A2 one take per beat are touched by compartment checks; groups now match the work, though no standard id is cited in the record.
deps: JSON-CHECK produces each unit verdict DONE at the shared head_sha; its own --unit producer defect (check_all.py requires --config) is named HELD in ready_when, so this type correctly cannot mint until that producer can reach DONE.

## Four lenses
category: review/readiness, role reviewer and default_lane reviewer now agree; atomic 9 min bucket 10 fits one validator sweep.
video-agnostic: clean; video_config and validators are mint fills, no video or unit names in the type.
compartment: video is right for a sweep over every unit file of one video.
information flow: review label right; findings flow to repair children only on the exit-1 branch — on a clean re-run a findings record's repairs flow nowhere and are never confirmed.

verdict: change
change: deliverable 1 compares the record with the re-run — check_all exit 0 requires total findings 0 in the record, exit 1 requires findings>0 with the exact count and every repairs id confirmed by jobs.py children regardless of branch, so the 49-findings-plus-fake-repair record refuses
change: bind <validators> to a known set (mint rule or check) so every named validator is one the check actually re-runs, or record each non-compartments validator's command and re-run it; an invented validator name must refuse
change: hq note bound to <instance_id> and outcome (container_checks note --instance with keys), refusing "x: a b c d e"
