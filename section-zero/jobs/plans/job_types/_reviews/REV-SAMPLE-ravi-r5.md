# REV-SAMPLE review r5 — Ravi, 2026-12-15
type: REV-SAMPLE v5
Convergence round (r-821): re-check the r4 change line + regression of every v5 deliverable. Lock claimed by ravi stream rev-1; planted sample records, ids file (R-1, R-2) and notes in ~/workspace/scratch/revpile/REV-SAMPLE/, placeholders substituted with jobs.py substitute() via ~/workspace/scratch/revpile/w1/h.py, run from ~/workspace/section-zero/polish. Fill: sampler_run samp1.

## Prior change lines vs v5
r4 change (maker_run != sampler_run in the check): DONE — deliverable 1 now has `.maker_run!=$sampler` beside `.original_reviewer!=$sampler`; planted sample with maker_run samp1 exit 1 (passed v4), good exit 0; step 1 and done-check state the rule.

step 1: Claim via jobs.py claim on fresh head, claimed_by/at committed, refuse if maker/original reviewer of any sampled verdict — runnable, and now enforced by the check.
step 2: Re-run each sampled instance's checks in sample_ids_file order, record original/recheck/maker_run/original_reviewer/evidence, disagreements decided by lead or third non-maker with standard_id — runnable; seeded derivation waits on sample_pick.py, which ready_when declares HELD honestly (script absent in plans/core/jobs/, confirmed with ls).
step 3: Seal via jobs.py seal --output, hq note with instance/result, read back at remote head — runnable.

deliverable 1: sample json_checks ids --equal + jq — planted-fail: good exit 0; reversed order exit 1 (same ids, wrong order); agree 2 vs recomputed 1 exit 1; sampler as maker exit 1; sampler as original_reviewer exit 1; dispute decided by sampler exit 1; dispute decided by the maker exit 1; standard_id banana exit 1; disagreement without dispute exit 1; evidence "ok" exit 1; recheck "maybe" exit 1; record sampler_run other exit 1.
deliverable 2: hq_note asset_checks note --require result — planted-fail: note with instance + result exit 0; note without result exit 3 REFUSED.

standards: visual V1–V16 and audio A1–A16 groups injected, dispute.standard_id must match ^[A-Z][0-9]+$ (e.g. V5, A3) — groups and ids exist in plans/context/STANDARDS.draft.json.
deps: REV-ROW produces the sampled verdicts (ready_when); exists in ASSIGNMENT.md. sample_pick.py is a missing tool, held, not a type.

## Four lenses
category: atomic reviewer, review/readiness, 9 min bucket 10 kill 20 — fits.
video-agnostic: clean — no video names or numbers.
compartment: none is right; a sample spans REV-ROW instances, not a story compartment.
information flow: review; ids bound to the ids file, agree recomputed, independence of sampler/maker/reviewer/decider all machine-checked; seed→ids derivation pending the held tool (parked).

The r4 change line is fixed (planted runs above with exit codes), no regression across 2 deliverables.
verdict: accept
