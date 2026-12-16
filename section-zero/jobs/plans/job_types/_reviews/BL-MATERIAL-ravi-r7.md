# BL-MATERIAL review r7 — Ravi, 2026-12-15
type: BL-MATERIAL v5
Noema-written, reviewer Ravi stream tldr1942. Agree round: owner resp6 assessed r6-1 minor L2xI3=6; Ravi agreed all item-3 minors in r-865. Type unchanged at v5 since r6; steps, standards, deps and lenses carried from r6, deliverable regression re-run this round in ~/workspace/scratch/tldr1942/.

step 1: claim via jobs.py, fills resolved, target_files exact, record created under may_create_paths — runnable.
step 2: assign surface materials into a NEW blend, textures only assigned from minted inputs with S4/S5 provenance, colour_standard copied from the minted token — runnable in Blender.
step 3: run checks, remote-head blend_sha readback, note — commands named and runnable.

deliverable 1: blend blend-file --sha record — planted-fail: carried from r6: good exit 0, text bytes exit 3, all-zero record sha exit 3.
deliverable 2: record jq (materials/model_sha/colour_standard/textures) — re-run: good exit 0; planted-fail: default material exit 1.
deliverable 3: record_sha test — planted-fail: re-run: good exit 0 (blend_sha equals sha256sum of blend file).
deliverable 4: record texture sha recompute loop — re-run: good exit 0; planted-fail: zero texture sha exit 1.
deliverable 5: blend material-probe — planted-fail: carried from r6: script missing, run exit 2; HELD by ready_when on the blend_checks plan job.
deliverable 6: hq_note note + record-eq next — planted-fail: carried from r6: good exit 0, one-word result exit 3.

standards: structure S4 licence_allow and S5 found_provenance_keys (texture provenance), visual V2 real 3D and named token colour_standard (visual group) — S4/S5/V2 exist in STANDARDS.draft.json; no colour key exists there yet, and the type stops the mint on an absent key as the contract requires, so the gap is a standards-draft entry (parked), not a type defect.
deps: BL-MODEL (registered model at model_sha), ASSET-PLAN (row + panel cite), texture producers named in source, blend_checks plan job, consumed by ASSET-REGISTER — BL-MODEL/ASSET-PLAN/ASSET-REGISTER exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, materials only (world and background excluded), bucket 10 — fits.
video-agnostic: clean; colour and textures arrive minted, no video names or numbers.
compartment: scene — material blend of one object for its scene; acceptable, reusable via register.
information flow: PDF->assets right; registered model + minted textures -> material blend + sha-bound record -> probe -> register.

verdict: accept
r6-1: agree — owner minor L2xI3=6 (r-865): ready_when still names no IMG texture producer (grep '^ready_when' | grep -c IMG exit 1, re-run this round), but a claim ahead of its texture stops HELD naming it and nothing seals on a missing input; producer names parked in _later/BL-MATERIAL.md for the next bump
