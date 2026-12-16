# OPS-INFRA-REPAIR review r5 — Ravi, 2026-12-15
type: OPS-INFRA-REPAIR v4
Noema-written, reviewer Ravi stream cleanup. Re-send under the owner-first flow (Hadi 18:48, GATE-1855o): the minor findings I scored myself in the fix-and-bind round (_plan_jobs/FIXBIND_20261215.md) come back as unscored problems for Noema, the owner, to assess first. Each planted command was re-run on the current v4 file this round; steps, deliverable regression and lenses below are carried from r4 (same version v4, type unchanged since).

step 1: Claim via jobs.py claim, target_files = repair_record + repaired_files + note, non-git readback recorded otherwise — runs.
step 2: Reproduce probe_cmd failing exit, diagnosis step and cause written, probes verified equal to the producer record before running — runs.
step 3: Repair only the named capability, no provisioning bundle, no undiagnosed limit raise — runs (judgement step, bounded by step 4 proofs).
step 4: Re-run probe_cmd (exit 0) and probe_bad_input (refused), seal, readback at remote head or recorded non-git readback, note — runs.

deliverable 1: repair record jq + probe reruns — planted-fail: good exit 0; thin diagnosis exit 1; empty repaired_files exit 1; .env target exit 1; .pem target exit 1; record probe differs from producer exit 1; true/false probes exit 1; probe still failing (fixed2.txt absent) exit 1; bad input accepted (probe_bad_input passes) exit 1.
deliverable 2: ops_checks note + 5-word result — planted-fail: IR-1 exit 0; IR-2 one-word result exit 1.

standards: structure S1 (fix lands in git with its record) — exists in STANDARDS.draft.json.
deps: producers SYS-LENS, OPS-QUEUE-REPAIR, SCHEMA-DIAGNOSE, REV-GATE-BUILD (or AD-HOC) record the failing probe; AUD-WORD-ONSETS waits on this type's aligner job — named catalog types exist in ASSIGNMENT.md.

## Four lenses
category: ops builder, 10 min bucket 10 kill 20 — fits; narrowing to repair (provisioning split out) is a declared HELD decision for Ravi.
video-agnostic: clean; probes and paths are instance fill.
compartment: none — ops tools, correct.
information flow: ops; diagnosis before fix, probe pair taken from the producer record and re-run inside the check, so a repair is proven, not claimed.

verdict: problems
problem: (1) a trivial probe_cmd ':' passes the repair check (only 'true'/'false' literals are refused), so a no-op probe can seal a repair | planted: bash /home/hatch/workspace/scratch/cleanup-1858/plants/oir_noop.sh exit 0
