# IMG-EDIT review r7 — Ravi, 2026-12-15
type: IMG-EDIT v6
Noema-written (writer Noema, reviewer Ravi), stream manifesto (claim lock IMG-EDIT.review.v6 held by ravi/manifesto); edge audit after r6 accept (r-821/r-828 edge exception): source producer/registry pin, consumer ASSET-REGISTER measured dims, edit-instruction provenance. Fixtures in ~/workspace/scratch/manifesto2000-w10/ via harness.py: sourceA 2400x1350 (the registered approved image), sourceB a different 2400x1350 image, output a 1920x1080 crop of A, S5 provenance keys, anchor bounds 0.45..0.55, instance IMG-1. Every IMG-EDIT deliverable check extracted verbatim from the type front matter and run with honest tokens: exits [0,0,0,0,0,0,0,0,0,0,0]. ASSET-REGISTER deliverable 1 likewise verbatim; ASSET-PLAN edge via plan_check.check on the row shapes below.

## Edge audit
Source pin: ready_when says a registered approved source at pinned sha, but instance_fill/source name no registry file or sha, no producer_instance, no plan_row/asset_id (grep of instance_fill: none of registry/producer_instance/plan_row/asset_id), source_provenance_file carries no @sha pin, and no deliverable ever hashes <source_file>. Swapped-sha plant: edit_record and the mint <source_sha256> token both name sourceB's sha while the output and provenance really come from sourceA — all 11 verbatim checks exit [0,0,0,0,0,0,0,0,0,0,0], identical to honest. Step 1 prose tells the worker to verify the source sha, but nothing in the proof set does, and the registry/producer that supposedly approved the source is never named, so a swapped source seals with provenance carried from a different image.
Edit instruction: ready_when/inputs/resolve take operation, anchor and sticker from the ASSET-PLAN row, but plan_check ROW_KEYS = {id,medium,role,cite,producer,reuse,depends,occurrence}: a hero row producer IMG-EDIT with operation=crop, anchor_x=0.5 refuses "extra row keys ['anchor_x','operation']", with depends=hero-src refuses "depends only for modifier producers" (IMG-EDIT is not in MODIFIERS), and the same row with neither passes (check returns None). No IMG-EDIT deliverable opens <asset_plan> either, so operation and the anchor bounds are mint assertions with no producer that can emit them and no check that reads them back.
Consumer dims: edit_record carries crop_w/crop_h but no measured output width/height, so ASSET-REGISTER self-asserts measured and its verbatim deliverable 1 never measures the asset file: measured 3840x2160 on the real 1920x1080 output exit 0, measured 1080x1080 exit 0 at image_min_px=1080. The scalar <image_min_px> also cannot carry the standards pair [1920,1080]: honest measured 1920x1080 exit 1 at image_min_px=1920 and exit 1 at image_min_px=[1920,1080], so the only mint value that lets an honest IMG-EDIT output register is 1080, which under-enforces width.

step 1: fresh-head claim, then verify sha256sum of the source file against the pinned approved image — prose only, no deliverable re-proves it (problem 1).
step 2: apply the one named operation, preserve anchor within tolerance, write edit_record with provenance, shas, anchor and crop rectangle — operation/anchor source cannot be emitted by ASSET-PLAN (problem 2).
step 3: run every deliverable check and planted refusals, seal, readback re-runs dims/content/still-ext and sha on fetched bytes, note — runnable; readback still never hashes the source or measures output dims into the record (problems 1, 3).

deliverable 1: file dims --min 1920x1080 — honest exit 0; planted-fail: 1280x720 output exit 3.
deliverable 2: file content --min-std 12 — honest gradient exit 0; planted-fail: flat grey frame exit 3.
deliverable 3: file still-ext — real png exit 0; planted-fail: text bytes named .png exit 3.
deliverable 4: file provenance S5 keys + S4 licences — honest cc0 exit 0; planted-fail: licence_name cc-by-nc exit 3.
deliverable 5: file record-sha-full output_sha256 — honest exit 0; planted-fail: zero output sha exit 3.
deliverable 6: file record-eq operation/source_sha256 — honest crop exit 0; planted-fail: operation cutout against minted crop exit 3, but swapped sourceB sha exit 0 (problem 1).
deliverable 7: file record-values anchor bounds 0.45..0.55 — honest 0.5 exit 0; planted-fail: anchor_x 0.9 exit 3.
deliverable 8: file output sha != source sha token — honest exit 0; planted-fail: token set to the output sha exit 1.
deliverable 9: file crop rectangle inside source frame — honest exit 0; planted-fail: crop_x 2000 + crop_w 1920 over 2400 exit 1.
deliverable 10: file provenance lines byte-equal to source provenance — honest exit 0; planted-fail: invented source_url line exit 1.
deliverable 11: hq_note result/next three words — honest exit 0; planted-fail: one-word next exit 3.

standards: visual V2, V4 sticker, V8 image_min_px [1920,1080], V9 image_provenance_keys, V10 image_min_std; structure S1, S4 licence_allow, S5 found_provenance_keys — all exist in STANDARDS.draft.json.
deps: IMG-FIND, IMG-GENERATE, ASSET-PLAN, OPS-INFRA-REPAIR, ASSET-REGISTER, BEAT-VISUAL-ADD — all exist in ASSIGNMENT.md; the edges to ASSET-PLAN and ASSET-REGISTER are the broken ones above.

## Four lenses
category: atomic asset builder, one operation on one image, 7 min bucket 10 — fits.
video-agnostic: clean; frame, floors, keys and licences all from standards at mint.
compartment: scene with the stated D6 decision point against ASSET-REGISTER; acceptable.
information flow: assets->assets right in shape, but the source identity, the edit instruction and the measured output dims cross the edges unbound (problems 1-3).

problem: (1) EDGE IMG-FIND/IMG-GENERATE/ASSET-REGISTER: no registry/producer/plan_row pin in instance_fill and no deliverable hashes <source_file>, so a swapped source_sha256 seals provenance from a different image | planted: python3 ~/workspace/scratch/manifesto2000-w10/harness.py (swapped sourceB sha, output+provenance from sourceA, all 11 verbatim checks) exit 0
problem: (2) EDGE ASSET-PLAN: operation/anchor/sticker are read from the plan row but plan_check refuses those row keys and depends for IMG-EDIT, and no deliverable opens <asset_plan>, so the edit instruction has no producer and no proof | planted: python3 ~/workspace/scratch/manifesto2000-w10/harness.py (plan row +operation/anchor refused, +depends refused, bare row passes) exit 0
problem: (3) EDGE ASSET-REGISTER: edit_record carries no measured output dims and the register check trusts self-asserted measured under a scalar image_min_px that cannot encode the [1920,1080] pair, so dims lies register and honest 1920x1080 refuses at 1920 | planted: python3 ~/workspace/scratch/manifesto2000-w10/harness.py (measured 3840x2160 on 1920x1080 asset, register deliverable 1 verbatim) exit 0

verdict: problems
