# ASSET-PACK-REVIEW review r5 — Ravi, 2026-12-15
type: ASSET-PACK-REVIEW v4
Noema-written (ASSIGNMENT row 44), reviewer Ravi stream tldr1522; convergence round (r-821/r-828): r4 change line rechecked + regression of all 3 checks run verbatim on planted inputs in ~/workspace/scratch/tldr1522b/ via harness.py (row_count 2, entries P1/P2 producer_instance IMG-P1/IMG-P2, asset files with recomputed sha256).

## r4 change line vs v4
Non-maker proof: NOT fixed. Deliverable 1 still tests `.producer_instance!=$me` with $me=<claimed_by>, comparing a producer instance id to the reviewer's worker id, and step 2 still states that comparison as the non-maker proof. ASSET-REGISTER confirms producer_instance is an instance id (its registry entry carries producer_instance, claimed_by is the separate worker field). Planted reviewer claimed_by builder-2 (the worker who claimed both producer instances) exit 0; the test only refuses the nonsense case claimed_by == "IMG-P1" exit 1. Check exits 0 on wrong input: the maker can review and approve their own pack.
Broken-edge check: ASSET-PACK, ASSET-REGISTER, ASSET-PLAN, PDF-FINAL100 all exist in ASSIGNMENT.md; producer_check 98 types, 0 orphan ready tokens; check_types 0 defects. The producer_instance namespace mismatch above is the one broken edge, proven by the builder-2 plant.

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work — runs.
step 2: Non-maker proof then per-row sha recompute, V8/V9/V10 sample opens, flip approved|rejected with reason — runs, but the non-maker proof it names compares instance id to worker id.
step 3: Seal with remote readback, note instance/verdict/coverage, on fail mint -R redos and HELD pack before seal — runs.

deliverable 1: registry status jq + sha loop — good reviewer-1 exit 0; planted-fail: wrong sha on approved row exit 1, unflipped registered row exit 1, empty reason exit 1; but claimed_by builder-2 (producer claimer) exit 0 (WRONG, non-maker not checked).
deliverable 2: verdict_record tied to registry — good pass 2/2 exit 0, honest fail 1/2 exit 0; planted-fail: verdict pass with 1/2 approved and one rejected exit 1.
deliverable 3: note_check instance/verdict/coverage — good note (header, verdict pass, coverage 2/2, result line) exit 0; planted-fail: verdict: maybe exit 1.

standards: visual V8 image_min_px, V9 image_provenance_keys, V10 image_min_std (sample opens in step 2) — all exist in STANDARDS.draft.json.
deps: ASSET-PACK mints it as terminal child; ASSET-REGISTER siblings DONE at sha produce the rows; ASSET-PLAN rows at plan_sha; PDF-FINAL100 owns the final pdf_sha — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic reviewer lane, 8 min bucket 10 kill 20 — fits.
video-agnostic: clean; unit, shas and row_count minted, no film values.
compartment: unit pack review on the unit registry — right depth.
information flow: PDF->assets receiver review with shas recomputed; maker/reviewer separation still leaks across two id namespaces.

verdict: change
change: deliverable 1 non-maker test is still vacuous in v4 — `.producer_instance!=$me` compares an instance id to the reviewer's worker id, so planted claimed_by builder-2 (claimer of both producer instances IMG-P1/IMG-P2) exits 0; read each row's producer instance file (plans/job_instances/<producer_instance>.md claimed_by) and refuse when it equals <claimed_by>, so the builder-2 plant exits nonzero
