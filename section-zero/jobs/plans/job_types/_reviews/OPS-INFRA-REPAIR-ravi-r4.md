# OPS-INFRA-REPAIR review r4 — Ravi, 2026-12-15
type: OPS-INFRA-REPAIR v4
Noema-written (ASSIGNMENT row 93), reviewer Ravi stream rev-4; convergence round (r-821): r3 change lines rechecked + regression of both checks. Planted inputs in ~/workspace/scratch/revpile/OPS-INFRA-REPAIR/ (fixed.txt, producer records prod/prod2/prod3/prod-tf, repair records good/thin/nofiles/secret/pem/recdiff/rec-tf/unfixed/badaccepted, notes IR-1/IR-2), via ~/workspace/scratch/revpile/w4run.py from ~/workspace/section-zero/polish (probe_cmd `test -s <dir>/fixed.txt`, probe_bad_input `test -s <dir>/missing.txt`).

## Prior change lines vs v4
r3 probe values bound to producer + builtin plant + diagnosis content: DONE — jq slurps <producer_record> and requires fill == producer == repair record for both probes (repair record probe_cmd "true" vs producer exit 1; instance fill differing from producer exit 1); literal true/false refused even when producer agrees (exit 1); diagnosis_step and diagnosis_cause need >=3 words (thin "broken" exit 1).
r3 repaired files land with the seal: DONE — step 1 mint rule puts every repaired_files path in target_files (or a non-git readback command + sha256 in the record), do_not_pick_when refuses unrecorded non-git targets, and the commit checker refuses files outside target_files; deliverable 1 requires repaired_files non-empty (empty exit 1).
r3 note words + secret refusal as a check: DONE — note needs a 5-word result (IR-2 "fixed" exit 1, IR-1 exit 0); repaired_files are regex-refused for .env/secret/.pem/.key/id_rsa (config/.env exit 1, keys/server.pem exit 1).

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

verdict: accept
