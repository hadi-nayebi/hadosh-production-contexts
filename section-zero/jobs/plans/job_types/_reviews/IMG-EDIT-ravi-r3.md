# IMG-EDIT deep review r3 — Ravi, 2026-12-15
type: IMG-EDIT v3 (Noema) · method: whole type + r2 read; every deliverable check run verbatim on planted images/records in ~/workspace/scratch/tldr1321-main/

## r2 change lines vs v3
DONE: dims+content+still-ext replace the nonexistent image mode; alpha gap stated as HELD on OPS-INFRA-REPAIR alpha job, crop-only may mint; variants dropped, V4 sticker named; ready_when pins IMG-FIND/IMG-GENERATE DONE at source sha; provenance/anchor tokens in resolve; standards [visual, structure]. Remaining holes below are in the crop path that can mint today.

step 1: Claim via jobs.py claim, loser takes other work, then verify sha256sum source_file equals source_sha256 — claim fixes which approved image is edited, good.
step 2: Edit applies the one named operation only, preserves anchor within anchor_tol, writes edit_record carrying provenance keys plus operation and shas — no crop rectangle is recorded, so what crop was applied is nowhere in the record.
step 3: Check + seal runs every deliverable check and planted refusals, readback re-opens sealed image and re-runs dims/content/still-ext + sha256 — readback proves bytes landed, not that an edit happened.

deliverable 1: dims min frame — 800x600 noise exit 0, 64x48 small exit 3, run; planted-fail: an opaque photographic copy with no cutout passes dims exit 0 (HELD gate covers cutout, but the same copy as a crop also passes, see deliverable 5).
deliverable 2: content min-std — noise exit 0, fully transparent exit 3, run; planted-fail: random noise with no subject passes exit 0, content proves variance, never subject or operation.
deliverable 3: still-ext — png exit 0 run; planted-fail: none in the mode itself, it only ties codec to extension.
deliverable 4: provenance require keys + licences — invented source_url https://example.com/invented.png passes exit 0 without licence keys, and licence_name CC0 refused exit 3 only because allow-list matching is case-sensitive against the minted token; planted-fail: provenance values are never compared to the source provenance record, so carried-forward is asserted, not proven.
deliverable 5: record-sha-full output_sha256 — planted-fail: output_file byte-identical to source (output_sha256 == source_sha256, a crop that changed nothing) exits 0; no check refuses output == source for crop/cleanup.
deliverable 6: record-eq operation/source_sha256 — exact values exit 0 run; planted-fail: operation crop with identical bytes passes, the operation label is self-asserted against no crop rect or diff.
deliverable 7: record-values anchor bounds — anchor 0.5/0.5 in bounds exit 0 run; planted-fail: anchor numbers are invented in the record, nothing measures the anchor in the output image, shifted-anchor plant cannot refuse until anchor mode exists yet crop mints today.
deliverable 8: hq_note note --require result,next --words 3,3 — good note exit 0 run; planted-fail: none found, words gate is real.

standards: visual V2 one asset one use, V4 sticker treatment, V8 image_min_px via frame tokens, V9 generated provenance keys, V10 image_min_std; structure S1 compartments, S4 licence, S5 found provenance keys — V8/V10 are checked, V2/V4/S5 provenance equality are context only.
deps: IMG-FIND or IMG-GENERATE DONE at pinned sha produces source + provenance record; ASSET-PLAN row produces operation/anchor; OPS-INFRA-REPAIR alpha job produces alpha/anchor modes; ASSET-REGISTER and BEAT-VISUAL-ADD consume the result.

## Four lenses
category: atomic builder asset/image, bucket 10 kill 20 fits one operation; crop claimable now, cutout honestly HELD.
video-agnostic: no video/unit names; operation enum and sticker treatment are generic.
compartment: scene kept with a stated D6 decision point against ASSET-REGISTER; anchor is scene-level, defensible.
information flow: assets->assets label right; flow breaks where provenance and operation cross from source record/plan row into edit_record without equality checks.

verdict: change
change: refuse output_sha256 == source_sha256 for crop/cleanup (no-op edit cannot seal) and record the crop rectangle in edit_record with bounds inside the source frame
change: provenance check compares carried values to the source provenance record (record-eq against minted source values), not presence only; invented source_url must refuse
change: anchor for crop mints is either measured by a checker mode or the type states anchor is reviewer-sampled in review_method with the contrasting-background open; self-asserted in-bounds numbers alone do not prove anchor preserved
