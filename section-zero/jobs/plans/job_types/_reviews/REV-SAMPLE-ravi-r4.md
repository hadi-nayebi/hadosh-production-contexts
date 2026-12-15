# REV-SAMPLE deep review r4 — Ravi, 2026-12-15
type: REV-SAMPLE v4
Noema-written per ASSIGNMENT.md row 73 (writer Noema, reviewer Ravi), owner fix n-1821-queueR4 answering r3; claimed tldr1345-rev, every deliverable check run verbatim tokens substituted on good + planted inputs in ~/workspace/scratch/tldr1345-a/REV-SAMPLE/ (run_checks.py)

## r3 change lines vs v4
DONE: dispute.decided_by must now differ from sampler, that sample's maker_run and its original_reviewer — planted lead decider exit 0, maker decider exit 1, original-reviewer decider exit 1, sampler decider exit 1. hq_note is asset_checks.py note --instance <instance_id> --require result — planted wrong-instance note exit 3, missing result exit 3, good note exit 0. Both r3 change lines are closed as written.
REMAINING HOLE, adjacent to the same rule: do_not_pick_when and step 1 refuse a sampler who made any sampled verdict, but deliverable 1 checks only original_reviewer != sampler; maker_run is merely non-empty. Planted record with sampler_run equal to a sample's maker_run on an agreeing sample exits 0 — the maker re-checks its own verdict and the check seals it, the exact self-review the dispute rule now forbids one step later.

step 1: Claim via jobs.py claim --by <your run id> on fresh head, claimed_by/at committed before work, refuse if sampler made or originally reviewed any sampled verdict; the original-reviewer half is check-enforced, the maker half is prose only.
step 2: Re-run each sampled instance's deliverable checks at its sha in sample_ids_file order, record original/recheck/maker_run/original_reviewer/evidence, disagreements to lead or third non-maker with dispute decision, decider and standard_id; real re-verification, and decider exclusions are now fully enforced.
step 3: Seal via jobs.py seal --output <sample_record>, hq note with instance/result keys bound by asset_checks, both files read back at the new remote head; sound seal, note binding now matches AB-RETIRE.

deliverable 1: sample json_checks ids --equal + jq agree/dispute — planted-fail: good record 1 agree 1 dispute decided by lead citing V2 exit 0, maker decides exit 1, original reviewer decides exit 1, sampler decides exit 1, agree 999 exit 1, sampler as original_reviewer exit 1, ids out of seeded order exit 1, dispute standard_id "visual" exit 1; but sampler_run == maker_run on an agreeing sample exit 0.
deliverable 2: hq_note asset_checks.py note --instance --require result — planted-fail: good note naming REV-SAMPLE-TEST-1 with result exit 0, note naming OTHER-9 exit 3, note without result key exit 3, all run.

standards: visual V2 real 3D only and V6 background belongs to the scene, audio A2 one take per beat and A3 sound-effect rule; standards_groups [visual, audio] injects both groups and dispute.standard_id cites the governing id on every disagreement.
deps: REV-ROW produces the effective/not-effective verdicts sampled here with maker_run/original_reviewer carried into the record; sample_ids_file derivation stays honestly HELD held_on plans/core/jobs/sample_pick.py, which does not exist yet (verified), so minting blocks until the seeded sampler lands.

## Four lenses
category: review/readiness atomic reviewer, role and default_lane agree, 9 min bucket 10 kill 20 fits re-running a small seeded sample.
video-agnostic: clean, no video names or numbers; effective/not-effective vocabulary matches REV-ROW.
compartment: none is right, a sample spans instances across units and writes into none of them.
information flow: review is right, record feeds maker/reviewer trust via agree rate and dispute outcomes per maker_run without touching unit JSON; self-sampled maker verdicts would poison that trust signal at its source.

verdict: change
change: deliverable 1 also requires maker_run != sampler_run for every sample (one jq clause beside original_reviewer != $sampler), so step 1's refuse-if-you-made-it rule is enforced by the check and the planted sampler-as-maker record exits 1
