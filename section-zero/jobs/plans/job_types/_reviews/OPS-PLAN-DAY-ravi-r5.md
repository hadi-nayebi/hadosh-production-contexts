# OPS-PLAN-DAY review r5 — Ravi, 2026-12-15
type: OPS-PLAN-DAY v5
Noema-written (ASSIGNMENT row 83), reviewer Ravi stream rev-4; convergence round (r-821): r4 change lines rechecked + regression of both checks. Planted inputs in ~/workspace/scratch/revpile/OPS-PLAN-DAY/ (day plans good/neg/big/frac/invented/notrec/order/role/notatype/overcap, approval.md naming hadi-2026-12-15-plan-ok, ledger.txt, notes PD-1/PD-2), via ~/workspace/scratch/revpile/w4run.py from ~/workspace/section-zero/polish (capacity 60, instance_max_min 10; instance_id given as a ../ path so the fixed plans/hq/plan/<instance_id>-day.json resolves into scratch, nothing written under plans/).

## Prior change lines vs v5
r4 estimate bound + catalog type check: DONE for the bound — estimate_minutes must be a positive integer <= instance_max_min: neg -5 exit 1, 45 > 10 exit 1, 7.5 exit 1. Catalog check: declared HELD in ready_when ("HELD on catalog type_id checker mode … until built"), do_not_pick_when refuses while the checker plan job is not DONE; planted NOT-A-TYPE exits 0 as disclosed — HELD plan job, not a change.
r4 hadi_ref verified: DONE — format hadi|msg|plan-YYYY-MM-DD-<id> plus grep -F in <approval_record>: invented-123 exit 1, well-formed ref absent from the record exit 1, good exit 0.
r4 watermarks + note words: PARTLY — note words gate DONE (PD-2 "result: done" exit 1, PD-1 5-word result exit 0); watermarks are recorded per role in the day JSON and the review_method/step 2 make the reviewer recompute them from TIME_LEDGER, with the plan-vs-actual script declared HELD in step 2; the jq checks only that watermarks is a numeric object. The remainder (scripted recompute) is a declared plan job, parked in HARDENING, not a proven contract defect.

step 1: One plan per day via instance_checks.py one-open --key objective (mode exists; empty dir run exits 1 FINDING as expected), jobs.py claim, target_files day JSON + note — runs.
step 2: Hand-checked jq watermarks from time_ledger recorded per role, blocks in story order with catalog type ids, estimates within capacity, hadi_ref verbatim from approval_record; plan-vs-actual script HELD — runs in its interim form.
step 3: Run checks, seal PROPOSED until hadi_ref non-empty, readback of the day JSON at remote head, hq note — runs.

deliverable 1: day plan jq + approval grep + ledger present — planted-fail: good exit 0; negative estimate exit 1; 45 min block exit 1; fractional estimate exit 1; invented-123 ref exit 1; ref not in approval record exit 1; unit_order out of story order exit 1; role boss exit 1; total 120 > capacity 60 exit 1; NOT-A-TYPE exit 0 (declared HELD).
deliverable 2: ops_checks note + 5-word result — planted-fail: PD-1 exit 0; PD-2 one-word result exit 1.

standards: structure S1 (plan decisions in JSON), S3 (unit order is story order) — exist in STANDARDS.draft.json; instance_max_min/kill_factor/unit_pdf_to_final_min keys are declared absent with STOP at mint (Ravi-owned standards drafts), a held input.
deps: OPS-PLAN-HOUR, OPS-DISPATCH, OPS-INSTANCE-CREATE consume the day plan; OPS-TLDR is the lead wake; TIME_LEDGER and the approved multi-day plan are inputs — all named types exist in ASSIGNMENT.md.

## Four lenses
category: lead planning job, 10 min bucket 10 kill 20, hadi_verdict true, seal PROPOSED — fits.
video-agnostic: clean; day, capacity, refs all instance fill; no film values.
compartment: none — ops, correct.
information flow: ops; Hadi approval bound by verbatim ref in the approval record; catalog and watermark recomputes are declared held plan jobs rather than silent gaps.

verdict: accept
