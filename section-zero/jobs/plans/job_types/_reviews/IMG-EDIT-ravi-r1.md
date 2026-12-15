# IMG-EDIT v1 — Ravi deep review r1 (2026-12-15, prep sprint)

Whole file read; deliverable checks run for real with planted inputs (below).

step 1: claim-first-commit-wins is right, but the source image is not pinned by sha and the edit spec (cut-out of what, which variants) is not in instance_fill, so scope is whatever the worker decides
step 2: "cut-out transparency cleanup variants phone/desktop" defines no alpha-clean criterion (fringe pixels, semi-transparent edge band), no variant sizes, and phone/desktop variants contradict one render frame: the compiler scales, assets do not fork per device
step 3: seal plus remote readback is right, but readback never compares anchor/dimensions/alpha of the sealed file against the source

deliverable 1: jobs.py check only proves changed files equal target_files and JSON pointers stay inside target_paths; the image is never opened. planted-fail: ran it on {"alpha":"dirty","variants":["16x16"],"anchor":[9999,-5]} — CHECK PASS exit 0; dirty alpha, thumbnail variant and out-of-frame anchor all pass, and a non-JSON image target is skipped entirely
deliverable 2: hq_note check is bare test -f, proves existence only. planted-fail: empty submit note passes exit 0 (ran it); use test -s plus instance_id grep

standards: V8 (images at least render-frame size — a 16x16 "phone variant" violates it; variants must be >= frame or dropped) V9 (provenance keys non-empty — edit must carry source provenance forward plus edit record) V10 (real content, blank/flat refused — cut-out must not empty the frame) V4 (1D items are die-cut stickers with cream/shadow/float — cut-out style is a standard, not worker taste)
deps: ready_when "image asset" is prose, not a producing type; producers are IMG-GENERATE and IMG-FIND, consumer is ASSET-REGISTER (anchor/scale/alpha fields must match its manifest definition — currently undefined on both sides)

Lenses:
- category: atomic builder is right, but cut-out + variant generation are two operations; variants belong to the compiler/render, keep this type to alpha/anchor cleanup of one image.
- video-agnostic: clean; variant sizes and alpha thresholds belong in visual standards.
- compartment: declared scene, but an image asset registers at unit (ASSET-REGISTER) and is placed by scene JSON; edit itself is asset-level — declare the compartment the manifest uses so anchor coordinates mean one thing.
- information flow: PDF->assets is right for a panel-derived image; for a found/generated image the flow is asset->asset with provenance carried (V9).

verdict: change
change: deliverable 1 check opens the image: dimensions >= render frame (V8), alpha present with fringe/edge criterion stated and measured, anchor inside frame and equal to source anchor within stated tolerance, content std-dev per V10; planted dirty-alpha/thumbnail input must exit nonzero
change: drop phone/desktop variants (compiler scales) or define variant sizes in standards; step 2 states cut-out criterion and V4 sticker treatment where applicable
change: ready_when/inputs name IMG-GENERATE|IMG-FIND; source pins image sha; provenance carried per V9; deliverable 2 test -s plus instance_id grep
