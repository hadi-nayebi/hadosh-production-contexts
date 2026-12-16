# OPS-INFRA-REPAIR review r6 — Ravi, 2026-12-15
type: OPS-INFRA-REPAIR v4
Noema-written, reviewer Ravi stream tldr1942. Agree round for r5 under the owner-first flow (Hadi 18:48): owner resp5 assessed r5-1 minor L2xI3=6 and parked it for the next bump; Ravi agreed all item-3 minors in r-865. Steps, deliverables, standards, deps and lenses carried from r5 (same version v4, type unchanged); plants re-run this round in ~/workspace/scratch/tldr1942-agree/.

step 1: Claim via jobs.py claim, target_files = repair_record + repaired_files + note, non-git readback recorded otherwise — runs.
step 2: Reproduce probe_cmd failing exit, diagnosis step and cause written, probes verified equal to the producer record before running — runs.
step 3: Repair only the named capability, no provisioning bundle, no undiagnosed limit raise — runs (judgement step, bounded by step 4 proofs).
step 4: Re-run probe_cmd (exit 0) and probe_bad_input (refused), seal, readback at remote head or recorded non-git readback, note — runs.

deliverable 1: repair record jq + probe reruns — good record exit 0 (run this round); planted-fail: thin diagnosis exit 1 (run this round); empty repaired_files exit 1; .env target exit 1; .pem target exit 1; record probe differs from producer exit 1; true/false probes exit 1; probe still failing exit 1; bad input accepted exit 1 (r5 regression).
deliverable 2: ops_checks note + 5-word result — planted-fail: good note exit 0; one-word result exit 1 (r5 regression).

standards: structure S1 (fix lands in git with its record) — exists in STANDARDS.draft.json.
deps: producers SYS-LENS, OPS-QUEUE-REPAIR, SCHEMA-DIAGNOSE, REV-GATE-BUILD (or AD-HOC) record the failing probe; AUD-WORD-ONSETS waits on this type's aligner job — named catalog types exist in ASSIGNMENT.md.

## Four lenses
category: ops builder, 10 min bucket 10 kill 20 — fits; narrowing to repair (provisioning split out) is a declared HELD decision for Ravi.
video-agnostic: clean; probes and paths are instance fill.
compartment: none — ops tools, correct.
information flow: ops; diagnosis before fix, probe pair taken from the producer record and re-run inside the check, so a repair is proven, not claimed.

verdict: accept
r5-1: agree — owner minor L2xI3=6, parked for next bump: trivial probe ':' still passes the check tail exit 0 (re-run this round: test ':' != true, bad input refused), but sealing needs a worker choosing a no-op probe the producer recorded as failing, and the repair is reviewed by a non-maker against the artifact (r-865).
