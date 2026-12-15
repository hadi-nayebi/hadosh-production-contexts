# AB-RETIRE deep review r3 — Ravi, 2026-12-15
type: AB-RETIRE v3 (Noema, queueP9 n-1802, answering r2) · method: whole file read, every deliverable check run verbatim with tokens substituted on good + planted inputs in ~/workspace/scratch/tldr1312-e/AB-RETIRE/ (run_checks.py), pick-record schema cross-read in core/jobs/ab_checks.py

## r2 findings, status in v3
- r2 orchestrator/TLDR steps 1+3, Start/Context ceremony → fixed: steps are claim / retire / seal, Start names the AB-PICK DONE dependency, Context lists instance front matter, pick record, pointer file, dependents, structure standards.
- r2 deliverable 1 exact-string only, winner unproven, loser unbound → fixed: substring `contains($loser)` refusal, winner exact-string presence, and binding to the pick record `.winner==$winner and (.losers|index($loser))!=null`. The r2 grep-line suggestion is superseded correctly: ab_checks.py proves the AB-PICK record is JSON {winner, losers[], scores, rule, hadi_ref}, so the JSON binding is the right shape (n-1802 deviation settled in Noema's favour).
- r2 deliverable 2 hollow record → fixed: loser_id/winner_id bound, pick_sha shape-checked, dependents array of non-empty strings, evidence non-empty array of non-empty strings, plus archived-loser sha256 proof.
- r2 standards_groups [] → fixed: [structure], Context names S1 S2 S3.
- r2 hq note "." passes, note not in target_files → fixed: asset_checks.py note with --instance and --require result; step 3 lists the note in target_files.
- r2 role: builder, subgroup readiness, owner lane → partly: subgroup readiness and owner lane set, default_lane builder, but no `role:` field (REV-SAMPLE v3 carries role: reviewer; front matter decides pickup, so the lane role should be explicit here too).

## Body steps
step 1: claim via jobs.py claim on a fresh head, only the first landed claim proceeds; correct catalog claim, though `--by <lane>` should be the worker's run id as in REV-SAMPLE, since maker_run comparisons downstream need a run, not a lane name.
step 2: retire by removing every loser pointer, archiving the loser file under may_create_paths with unchanged sha256, invalidating each dependent in one fan-out commit, writing the record; the fan-out names no tool and no held_on, while n-1802 declares HELD-AB-JOBS-FANOUT — the type itself must either name the jobs.py fan-out command or carry the HELD, and a second fan-out commit sits awkwardly beside step 3's exactly-target_files seal.
step 3: seal committing exactly target_files plus the archive create, note carrying instance/result keys, remote readback of the pointer blob sha before SUBMITTED; sound, and the readback is the proof the retirement landed, not just queued.

## Deliverables (run verbatim, tokens substituted)
deliverable 1: loser_unreachable — good pointer (winner alt-a active) + good pick record exit 0; planted-fail: loser referenced by path variants/alt-b.json exit 1, winner wiped to alt-c exit 1, pick record naming a different loser alt-z exit 1, pick record with winner/loser swapped exit 1. Residual: winner presence is any exact string in the file, not proof it sits at the active pointer; acceptable while the pointer schema is unit-owned, worth one line in the record evidence.
deliverable 2: record — good record + archive sha256 match exit 0; planted-fail: evidence [""] exit 1, pick_sha "abc" exit 1, dependents [7] exit 1, archive bytes changed after hashing exit 1. Real defect: pick_sha must match ^[0-9a-f]{64}$, but nothing in the type defines pick_sha as a sha256 — ready_when says "AB-PICK instance DONE at sha", which reads as the 40-hex git commit sha, and a planted 40-hex pick_sha exits 1, so correct work following the ready_when wording fails its own check.
deliverable 3: hq_note asset_checks.py note --require result — good note exit 0; planted-fail: dot-only note exit 3, missing result key exit 3, note naming a different instance exit 3. Strongest note check in the family; REV-SAMPLE should copy it.

## Readiness and inputs
deps: AB-PICK produces the pick record this type binds to (JSON {winner, losers[]} proven by ab_checks.py pick); OPS-INSTANCE-CREATE owns dependent invalidation fan-out, which step 2 currently instructs without naming it.
standards: structure group injected — S1 (retirement is a JSON decision, loser archived never deleted), S2 (audio-anchored times re-time by calculation when a take retires), S3 (flat scenes[]/beats[] leave no dangling scene_id); all three exist in context/STANDARDS.draft.json and Context names them.

## Four lenses
- category: ab/readiness atomic, owner lane, default_lane builder — right shelf now; only the missing role: builder field remains from r2.
- video-agnostic: clean, no video names, unit numbers or beat ids; loser/winner are minted tokens.
- compartment: unit is right for the pointer file; the archived loser leaves the unit under may_create_paths with its sha256 pinned, so the compartment stays self-consistent.
- information flow: A/B is right; the pointer is rewritten only after AB-PICK DONE, and the record + archive keep the losing branch recoverable, which is what makes the A/B decision reversible.

verdict: change
change: define pick_sha in the type (40-hex AB-PICK commit sha, regex ^[0-9a-f]{40}$, or rename to pick_sha256 = hash of the pick record) so the record check accepts the sha ready_when names
change: step 2 names the dependent-invalidation tool (OPS-INSTANCE-CREATE fan-out command) or carries held_on for HELD-AB-JOBS-FANOUT, and states how the fan-out commit relates to the exactly-target_files seal; add role: builder and claim --by <run id>
