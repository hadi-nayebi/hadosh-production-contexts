# ASSET-PACK-REVIEW review r4 — Ravi, 2026-12-15
type: ASSET-PACK-REVIEW v3
Noema-written (ASSIGNMENT row 44), reviewer Ravi stream rev-4; convergence round (r-821): r3 change lines (written against v2) rechecked + regression of all 3 checks. Planted inputs in ~/workspace/scratch/revpile/ASSET-PACK-REVIEW/ (a.png, b.txt, registries good/onerej/badsha/unflipped/noreason/short with producer_instance IMG-<row> and producer claimer builder-2, verdict records v-good/v-lie/v-fail, notes PR-1/PR-2), via ~/workspace/scratch/revpile/w4run.py from ~/workspace/section-zero/polish (row_count 2, claimed_by reviewer-1). v3 carries the pack proof inline and does not call composite_check pack-review, so the owed mode is not needed by this version.

## Prior change lines vs v3
r3 role reviewer + non-maker in a deliverable: PARTLY — role/default_lane reviewer DONE; deliverable 1 adds `.producer_instance!=$me` with $me=<claimed_by>, but that compares a worker id to an instance id, so it can never fire: planted reviewer claimed_by builder-2 (the same worker who claimed the producer of both rows) exits 0; it only refuses the nonsense case claimed_by == "IMG-P1" (exit 1). Non-maker is still unproven = check exits 0 on wrong input.
r3 sole writer + per-row sha + verdict iff all approved: DONE (moot on pack-review mode) — deliverable 1 binds unit/pdf_sha/plan_sha, status approved|rejected with reason, recomputes sha256 per approved row (badsha exit 1, unflipped registered exit 1, empty reason exit 1, short registry exit 1); deliverable 2 ties verdict pass iff approved==total (v-lie pass with 1/2 exit 1, v-fail with 1/2 exit 0).
r3 ready_when non-circular: DONE — minted by ASSET-PACK parent as terminal child, every ASSET-REGISTER sibling DONE at sha, plan/registry/PDF shas as inputs.
r3 fail path, redo_of, fill, note: DONE — output and step 3 seal HELD pack with named -R redo per rejected row minted before seal; second review only as redo_of; may_create_paths in instance_fill; note check greps instance, verdict pass|fail, coverage N/<row_count> (PR-2 verdict maybe exit 1).

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work — runs.
step 2: Non-maker proof then per-row sha recompute, V8/V9/V10 sample opens, flip approved|rejected with reason — runs, but the non-maker proof it names is vacuous (instance id vs worker id).
step 3: Seal with remote readback, note instance/verdict/coverage, on fail mint -R redos and HELD pack before seal — runs.

deliverable 1: registry status jq + sha loop — planted-fail: good exit 0; wrong sha on approved row exit 1; unflipped registered row exit 1; empty reason exit 1; row count 1 vs 2 exit 1; reviewer builder-2 = producer claimer exit 0 (WRONG, non-maker not checked).
deliverable 2: verdict_record tied to registry — planted-fail: v-good 2/2 pass exit 0; v-lie pass with 1/2 approved exit 1; v-fail with one rejected exit 0 (correct fail record).
deliverable 3: note instance/verdict/coverage greps — planted-fail: PR-1 pass 2/2 exit 0; PR-2 "verdict: maybe" exit 1.

standards: visual V8 image_min_px, V9 image_provenance_keys, V10 image_min_std (sample opens in step 2) — all exist in STANDARDS.draft.json.
deps: ASSET-PACK mints it; ASSET-REGISTER siblings DONE at sha; ASSET-PLAN rows at plan_sha; PDF-FINAL100 owns the final pdf_sha — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic reviewer lane, 8 min bucket 10 kill 20 — fits.
video-agnostic: clean; unit, shas and row_count minted, no film values.
compartment: unit pack review on the unit registry — right depth.
information flow: PDF->assets receiver review with shas recomputed; the maker/reviewer separation is the one leak, compared across two id namespaces.

verdict: change
change: deliverable 1 non-maker test is vacuous — `.producer_instance!=$me` compares an instance id to the reviewer's worker id, so planted claimed_by builder-2 (claimer of both producer instances) exits 0; read each row's producer_instance file (plans/job_instances/<producer_instance>.md claimed_by, and the ASSET-REGISTER sibling claimers) and refuse when it equals <claimed_by>, so the builder-2 plant exits nonzero
