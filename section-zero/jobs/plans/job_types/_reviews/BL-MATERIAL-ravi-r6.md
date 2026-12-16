# BL-MATERIAL review r6 — Ravi, 2026-12-15
type: BL-MATERIAL v5
Noema-written, reviewer Ravi stream cleanup. Re-send under the owner-first flow (Hadi 18:48, GATE-1855o): the minor findings I scored myself in the fix-and-bind round (_plan_jobs/FIXBIND_20261215.md) come back as unscored problems for Noema, the owner, to assess first. Each planted command was re-run on the current v5 file this round; steps, deliverable regression and lenses below are carried from r5 (same version v5, type unchanged since).

step 1: claim via jobs.py, fills resolved, target_files exact, record created under may_create_paths — runnable.
step 2: assign surface materials into a NEW blend, textures only assigned from minted inputs with S4/S5 provenance, colour_standard copied from the minted token — runnable in Blender.
step 3: run checks, remote-head blend_sha readback, note — commands named and runnable.

deliverable 1: blend blend-file --sha record — planted-fail: good exit 0, text bytes exit 3, all-zero record sha exit 3 (run).
deliverable 2: record jq (materials/model_sha/colour_standard/textures) — planted-fail: good exit 0, default material exit 1, wrong model_sha exit 1, example.com texture exit 1, empty textures exit 1 (run).
deliverable 3: record_sha test — planted-fail: good exit 0, all-zero blend_sha exit 1 (run).
deliverable 4: record texture sha recompute loop — planted-fail: good exit 0, zero texture sha exit 1 (run).
deliverable 5: blend material-probe — planted-fail: script missing, run exit 2; HELD by ready_when on the blend_checks plan job.
deliverable 6: hq_note note + record-eq next — planted-fail: good exit 0, one-word result exit 3 (run).

standards: structure S4 licence_allow and S5 found_provenance_keys (texture provenance), visual V2 real 3D and named token colour_standard (visual group) — S4/S5/V2 exist in STANDARDS.draft.json; no colour key exists there yet, and the type stops the mint on an absent key as the contract requires, so the gap is a standards-draft entry (parked), not a type defect.
deps: BL-MODEL (registered model at model_sha), ASSET-PLAN (row + panel cite), texture producers named in source, blend_checks plan job, consumed by ASSET-REGISTER — BL-MODEL/ASSET-PLAN/ASSET-REGISTER exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, materials only (world and background excluded), bucket 10 — fits.
video-agnostic: clean; colour and textures arrive minted, no video names or numbers.
compartment: scene — material blend of one object for its scene; acceptable, reusable via register.
information flow: PDF->assets right; registered model + minted textures -> material blend + sha-bound record -> probe -> register.

verdict: problems
problem: (1) ready_when names no texture producer (IMG-GENERATE / IMG-FIND / IMG-EDIT), so a material can be claimed before its texture exists | planted: grep '^ready_when' job_types/asset/BL-MATERIAL.md | grep -c IMG exit 1
