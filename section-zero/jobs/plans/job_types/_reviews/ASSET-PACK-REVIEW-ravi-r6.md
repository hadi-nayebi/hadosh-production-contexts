# ASSET-PACK-REVIEW review r6 — Ravi, 2026-12-15
type: ASSET-PACK-REVIEW v5
Noema-written (ASSIGNMENT row 44), reviewer Ravi stream tldr1554b; convergence round (r-821/r-828): r5 change line rechecked + regression of all 3 checks run verbatim on planted inputs in ~/workspace/scratch/tldr1554b/ via harness3.py (row_count 2, entries P1/P2 producer_instance IMG-P1/IMG-P2 whose instance files carry claimed_by builder-2, asset files with recomputed sha256).

## r5 change line vs v5
Non-maker proof FIXED: deliverable 1 no longer compares producer_instance to the reviewer's worker id; it loops `for pid in $(jq -r '.entries[].producer_instance' <registry_file>)`, reads plans/job_instances/$pid.md, extracts its claimed_by (quotes stripped), and refuses when it equals <claimed_by> or the file/field is missing. Step 2 states the same proof. Plants: reviewer claimed_by reviewer-1 exit 0; claimed_by builder-2 (the worker who claimed both producer instances) exit 1 (was exit 0 in v4); quoted producer claimed_by "builder-2" still refuses builder-2 exit 1 and accepts reviewer-1 exit 0; missing producer instance file exit 1; claimed_by IMG-P1 (an instance id, not the maker worker) exit 0, correctly no longer the test.
Broken-edge check: ASSET-PACK, ASSET-REGISTER, ASSET-PLAN, PDF-FINAL100 all exist in ASSIGNMENT.md; producer_check 98 types, 0 orphan ready tokens; check_types 99 files, 0 defects. The producer_instance namespace mismatch is closed.

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work — runs.
step 2: Non-maker proof from each producer instance file's claimed_by, then per-row sha recompute, V8/V9/V10 sample opens, flip approved|rejected with reason — runs.
step 3: Seal with remote readback, note instance/verdict/coverage, on fail mint -R redos and HELD pack before seal — runs.

deliverable 1: registry status jq + sha loop + producer claimed_by loop — good reviewer-1 exit 0; planted-fail: maker builder-2 exit 1, wrong sha on approved row exit 1, unflipped registered row exit 1, empty reason exit 1, missing producer file exit 1.
deliverable 2: verdict_record tied to registry — good pass 2/2 exit 0, honest fail 1/2 exit 0; planted-fail: verdict pass with 1/2 approved and one rejected exit 1.
deliverable 3: note_check instance/verdict/coverage — good note (header, verdict pass, coverage 2/2, result line) exit 0; planted-fail: verdict: maybe exit 1.

standards: visual V8 image_min_px, V9 image_provenance_keys, V10 image_min_std (sample opens in step 2) — all exist in STANDARDS.draft.json.
deps: ASSET-PACK mints it as terminal child; ASSET-REGISTER siblings DONE at sha produce the rows; ASSET-PLAN rows at plan_sha; PDF-FINAL100 owns the final pdf_sha — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic reviewer lane, 8 min bucket 10 kill 20 — fits.
video-agnostic: clean; unit, shas and row_count minted, no film values.
compartment: unit pack review on the unit registry — right depth.
information flow: PDF->assets receiver review with shas recomputed; maker/reviewer separation now reads the producer instance's claimed_by, one id namespace.

verdict: accept
