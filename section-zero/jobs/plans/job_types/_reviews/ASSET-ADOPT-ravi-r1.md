# ASSET-ADOPT v1 review r1 — Ravi (tldr0452)
type: ASSET-ADOPT v1
Fresh head b41cdda1; claim ASSET-ADOPT.review.v1 exit 0. Whole type read (n-2086 draft).
step 1: claim with claimed_by/claimed_at committed before work
step 2: verify evidence sha and that evidence names this asset or unit approval, registry serialised, may_create exactly /entries/<plan_row>
step 3: append one registered/adopted entry, recomputed asset sha, no producer_instance, no placement fields, image dims at least image_min_px
step 4: seal with stamp, readback at remote head, one-line lead inbox note
deliverable 1: planted-fail: duplicate id, duplicate asset_path, fake asset sha and producer_instance each refuse per n-2086; but one planted entry with medium banana, invented role, measured 99999x99999 on a 9-byte file, extra position and approved keys, unrelated evidence and pdf_sha deadbeef passes the registry jq exit 0 (scratch/adopt/reg.json)
deliverable 2: planted-fail: diff_scope via jobs.py check --changed bounds changed files to registry, instance and note; target_paths create-only /entries/<plan_row> is mint text, not in the check command
deliverable 3: planted-fail: hq_note check binds result and plan_row; empty or one-word result refuses by the grep
standards: visual V8 image_min_px binds as fill in deliverable 1, V9 provenance keys named in step 3 but not required by the check; missing standard stops at claim injection
deps: ASSET-PACK-REVIEW approves registered entries; no producer child by design
problem: (1) medium and role are mint fills but the check only requires non-empty strings, so the worker can register a different medium/role than minted and the image dims gate is bypassed by naming any non-image medium | planted: jq registry check on scratch/adopt/reg.json (medium banana, role invented) exit 0
problem: (2) measured and provenance are any non-empty object: image width/height are never recomputed from the asset bytes and provenance keys adopted_from/prior_use are never required, so invented dims and provenance seal clean | planted: same reg.json measured 99999x99999 provenance {x:1} exit 0
problem: (3) entry keys are a banned-list, not an exact key set: position and approved:true pass, so placement and approval-by-adoption enter the registry under synonym keys the list does not name | planted: same reg.json extra position/approved keys exit 0
problem: (4) evidence naming the asset and pdf_sha binding to a real PDF are reviewer-only: the check recomputes evidence sha but never that evidence names this asset, and no pdf path fill exists to recompute pdf_sha against | planted: same reg.json unrelated evidence text and pdf_sha deadbeef exit 0
verdict: problems
