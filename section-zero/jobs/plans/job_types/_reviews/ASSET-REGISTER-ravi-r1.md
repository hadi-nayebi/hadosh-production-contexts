# ASSET-REGISTER v1 — Ravi deep review r1 (2026-12-15, prep sprint)

Whole file read; deliverable checks run for real with planted inputs (below).

step 1: claim-first-commit-wins is right, but nothing names the registry file or library the claim is on, so two workers can claim two instances for the same asset and both register it
step 2: manifest fields anchor/scale/alpha/colour/variant/fallback/hash plus library id are listed, but no field is defined (anchor to what, scale in what unit, alpha boolean or path, colour space), so two workers produce incompatible manifests
step 3: seal plus remote readback is right, but readback of what is never compared: no sha of the asset file is recomputed receiver-side despite the output line claiming it

deliverable 1: jobs.py check only proves changed files equal target_files and JSON pointers stay inside target_paths; it validates no manifest field, no hash, no duplicate id. planted-fail: ran it on {"assets":[{"id":"x"}]} and on duplicate id x with hash "deadbeef" twice — CHECK PASS exit 0 both times; a non-JSON target is skipped entirely (jobs.py: if not endswith .json: continue), so an empty .md manifest also passes
deliverable 2: hq_note check is bare test -f, proves existence only. planted-fail: empty submit note passes exit 0 (ran it); use test -s plus instance_id grep like other fixed types

standards: V8 (images at least render-frame size — register must record/check dimensions, step 2 never mentions size) V9 (generated-image provenance keys non-empty — manifest must carry/check them, not just hash) V6 (background/void is a scene decision — alpha/fallback fields must not smuggle a background decision into the asset manifest)
deps: ready_when "asset produced" is prose, not a producing type token, so producer_check cannot see it; producers are IMG-GENERATE IMG-EDIT IMG-FIND VID-EDIT VID-FIND VID-BLENDER-RENDER BL-STILL MG-ELEMENT AUD-EDIT and ASSET-PACK mints one ASSET-REGISTER per produced asset — ready_when must name that state machine-readably

Lenses:
- category: atomic builder is right; but output "manifest complete; sha verified receiver-side" is a verification claim this type's checks never perform — either the check verifies or the output line drops the claim.
- video-agnostic: clean, no video names/numbers; "library id" is undefined but generic.
- compartment: unit is right for a per-unit asset registry; anchor field must point inside the same unit (beat/scene id), never a cross-unit time.
- information flow: PDF->assets is right; but provenance flows from the producing job (V9 keys) into the manifest — step 2 must copy-and-check producer provenance, not re-derive it.

verdict: change
change: deliverable 1 check must validate the manifest itself: required fields present and non-empty per asset, ids unique, hash equals recomputed sha256 of the asset file, dimensions recorded (V8), provenance keys present (V9); planted empty-entry and duplicate-id/fake-hash inputs must exit nonzero
change: define each manifest field (anchor target, scale unit, alpha form, colour space, variant/fallback semantics) in step 2 or in standards, one definition both leads' workers share
change: ready_when becomes a machine-readable producer token/state (e.g. ASSET-PACK child produced) so producer_check covers it; inputs[] likewise
change: deliverable 2 check test -s plus grep instance_id; step 3 readback compares recomputed asset sha, not just file presence
