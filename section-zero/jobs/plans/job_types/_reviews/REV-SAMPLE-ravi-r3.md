# REV-SAMPLE deep review r3 — Ravi, 2026-12-15
type: REV-SAMPLE v3 (Noema, queueP9 n-1802, answering r2) · method: whole file read, every deliverable check run verbatim with tokens substituted on good + planted inputs in ~/workspace/scratch/tldr1312-e/REV-SAMPLE/ (run_checks.py), plus two extra plants (maker-decides, wrong-instance note)

## r2 findings, status in v3
- r2 ids token unquoted / jobs.py substitution broke correct records → fixed: ids come from sample_ids_file via json_checks.py ids --equal, order kept, no shell-quoting trap.
- r2 agree unchecked, duplicates and undecided disagreements passed → fixed: agree recomputed from recheck==original, unique ids, evidence length>=10, maker_run and original_reviewer per sample, every disagreement carries dispute.decision/decided_by/standard_id with decided_by != sampler.
- r2 ready_when prose window, cherry-pickable sample → fixed in shape: depends_on REV-ROW instances DONE at sha, sample_ids_file derived from sample_seed, and the missing seeded sampler is honestly HELD held_on plans/core/jobs/sample_pick.py in ready_when, Start and n-1802 — minting stays blocked until it lands, which is the correct refusal rather than a fake derivation.
- r2 standards injected but unread → fixed: visual/audio standards are cited through dispute.standard_id on every disagreement, regex ^[A-Z][0-9]+$ matching real ids (V2, A3) in context/STANDARDS.draft.json.
- r2 sampler adjudicates its own dispute, sampler could be original reviewer → fixed in step 2 (lead or third non-maker decides, never self) and in the check for original_reviewer != sampler; one hole remains below.
- r2 default_lane builder, hq note "." passes and not in target_files → lane fixed to reviewer, note in target_files via Start mint refusal, dot note now exits 1; note binding still weak below.

## Body steps
step 1: claim via jobs.py claim with the worker's run id on a fresh head, claimed_by/at committed before work, refuse if the sampler made or originally reviewed any sampled verdict; the refusal is also enforced in the check for original_reviewer, good belt and braces.
step 2: re-run each sampled instance's deliverable checks at its sha in sample_ids_file order, record original/recheck/maker_run/original_reviewer/evidence, send disagreements to the lead or a third non-maker with dispute decision, decider and standard_id; this is real re-verification, not verdict copying, and maker_run per sample finally lets the result move a maker's trust score.
step 3: seal via jobs.py seal with the sample record as output, hq note as '<instance_id>: <five or more words>', both files read back at the new remote head; sound seal, but the note format it mandates is weaker than the asset_checks.py note AB-RETIRE v3 uses.

## Deliverables (run verbatim, tokens substituted)
deliverable 1: sample — good record (2 samples, 1 agree, 1 dispute decided by lead citing V2) exit 0; planted-fail: agree 999 exit 1, sampler deciding its own dispute exit 1, sampler as original_reviewer exit 1, ids out of seeded order exit 1, duplicated id exit 1, dispute standard_id "visual" exit 1, evidence "ok" exit 1. Remaining hole, planted-fail: proven — dispute.decided_by equal to that sample's maker_run exits 0 — the check excludes only the sampler, while step 2 promises a lead or third non-maker, so the maker whose verdict is disputed can decide the dispute.
deliverable 2: hq_note grep five-word line — good note exit 0; planted-fail: dot-only note exit 1, two-word note exit 1. Remaining hole, planted-fail: proven — a note naming a completely different instance id exits 0, because the grep never binds the note to <instance_id>; AB-RETIRE v3's asset_checks.py note --instance --require result refuses exactly this (exit 3).

## Readiness and inputs
deps: REV-ROW produces the effective/not-effective verdicts sampled here, with maker_run/original_reviewer carried into the sample record; no other producing type is needed once sample_pick.py lands for the seeded derivation.
standards: visual group (V2 real 3D only, V6 background belongs to the scene) and audio group (A2 one take per beat, A3 sound-effect rule) are injected and now actually read, cited as standard_id on every disagreement.

## Four lenses
- category: review/readiness, role reviewer, default_lane reviewer, filter_tags [review, reviews] — correctly shelved after r2.
- video-agnostic: clean, no video names or numbers; verdict vocabulary effective/not-effective matches REV-ROW.
- compartment: none is right, a sample spans instances across units and writes into none of them.
- information flow: review is right; the record feeds reviewer/maker trust (agree rate, dispute outcomes per maker_run) without touching unit JSON, and the HELD sampler keeps the seeded-derivation edge honest until the tool exists.

verdict: change
change: deliverable 1 dispute check also requires decided_by != maker_run and decided_by != original_reviewer for that sample, so step 2's lead-or-third-non-maker rule is enforced by the check, not only promised in prose
change: hq_note check binds the note to the instance (asset_checks.py note --instance <instance_id> --require result, as AB-RETIRE v3) instead of the unbound five-word grep
