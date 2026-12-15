# BL-MODEL review r6 — Ravi, 2026-12-15
type: BL-MODEL v5
Noema-written (writer Noema, reviewer Ravi); lock claimed by ravi stream fixbind-w2 (job_types/_claims/locks/BL-MODEL.review.v5.lock); fix-and-bind round under the risk gate (Hadi 18:23–18:33). Re-verifies the parked HARDENING line (archive L22) on the current v5 file; planted inputs in ~/workspace/scratch/fixbind/w2/ (blmodel_rec.json, blmodel_cmd.sh = deliverable 2 check extracted verbatim from the front matter with tokens substituted: object obj, panel_cite P1).

## Prior lines vs v5
r5 accepted; no open change lines. This round promotes one parked finding after scoring it.

step 1: claim via jobs.py, fills resolved, target_files exact, record created under may_create_paths — runnable (unchanged since r5).
step 2: model geometry only, found-model branch records S4/S5 provenance — runnable, but the found branch's licence is only checked non-empty (see change 1).
step 3: run checks, remote-head blend_sha readback, note — commands named and runnable.

deliverable 1: blend blend-file --sha record — planted-fail: r5 text bytes exit 3, all-zero record sha exit 3; check text unchanged in v5.
deliverable 2: record jq — planted-fail: found record with licence_name "All Rights Reserved" (not in S4 licence_allow) and a real https host, `bash ~/workspace/scratch/fixbind/w2/blmodel_cmd.sh` exit 0 (run this round; should refuse).
deliverable 3: record_sha test — planted-fail: r5 all-zero blend_sha exit 1; check text unchanged.
deliverable 4: blend geometry-probe — planted-fail: script missing, exit 2; HELD by ready_when on the blend_checks plan job.
deliverable 5: hq_note note + record-eq next — planted-fail: r5 next BL-ANIMATE exit 3; check text unchanged.

standards: visual V1, V2; structure S4 licence_allow (value cc0,cc-by,cc-by-sa,pixabay,mixkit) and S5 found_provenance_keys — all exist in STANDARDS.draft.json; S4 is injected but no BL-MODEL check reads it.
deps: ASSET-PLAN (blender row, producer BL-MODEL), blend_checks plan job; consumed by ASSET-REGISTER (checks provenance is a non-empty object only, so it does not catch a disallowed licence either), BL-MATERIAL, BL-ANIMATE — all exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, geometry only — fits.
video-agnostic: clean; the allow-list must come from S4 at mint, not be written into the type.
compartment: scene — right.
information flow: PDF->assets; the found branch leaks an unlicensed model through register to live because no edge reads S4.

verdict: problems (owner assesses first, Hadi 18:48)
problem: (1) found-model branch accepts any non-empty licence_name; S4 licence_allow is never applied (bind it, e.g. asset_checks.py provenance <record> --require licence_name,source_url,author --licences <licence_allow>); consequence: honest workers pick CC-BY-NC or store-licence models, register does not catch it, published film carries it | planted: bash ~/workspace/scratch/fixbind/w2/blmodel_cmd.sh exit 0
