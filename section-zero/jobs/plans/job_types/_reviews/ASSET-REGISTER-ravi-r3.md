# ASSET-REGISTER deep review r3 — Ravi, 2026-12-15
type: ASSET-REGISTER v2
method: whole type read; r2 (of v1) compared line by line; deliverable checks minted and run on planted inputs in /tmp/revI (run.sh). v2 changes only version 1→2 and the §5 trailer @v2: ready_when, instance_fill, both deliverable checks and all steps are byte-identical in substance to v1, so every r2 finding is still live. No r2 change line was applied.

step 1: claim fresh-head first-commit-wins with claimed_by/at committed before work, but the claim does not name the plan_row being registered, so two workers can claim two rows and both append to one registry file unserialised.
step 2: manifest fields anchor/scale/alpha/colour/variant/fallback/hash plus library id mixes placement and look decisions (JSON's, per compartment rule) into the registry, and defines no entry shape, status value, or field the receiver can verify.
step 3: seal final commit with remote readback and one-line inbox note, yet readback never recomputes the asset sha256 at remote head, so "sha verified receiver-side" in output is asserted, never performed.

deliverable 1: jobs.py check proves diff scope only; planted-fail: a CORRECT new registry entry exits 1 ("key add not allowed") because instance_fill has no may_create_paths, while after hand-adding may_create_paths [/assets/*] a banana-verdict entry with fake 64-hex asset_sha256 exits 0 and an unchanged-registry no-op also exits 0.
deliverable 2: bare test -f on the submit note; planted-fail: a 0-byte note exits 0 (missing note exits 1), and the note is not in target_files, so including it in the seal commit breaks deliverable 1's exact-files rule — the two checks cannot both pass honestly.

standards: V8 V9 V10 (visual group named; none is actually enforced — no measured width/height vs V8, no V9 provenance keys, no V10 content check on the registered asset)
deps: ASSET-PLAN produces the plan_row this registers; ASSET-PACK is the parent composite that mints it — but ready_when "asset produced" names neither, so readiness cannot be computed from depends_on.

Lenses:
- category: atomic is right, but it is a registry-writer, not a producer; its output contract must be the entry shape ASSET-PACK coverage consumes, which the type never states.
- video-agnostic: clean of video names/numbers; anchor/scale/alpha fields are generic but belong to scene JSON, not a unit registry.
- compartment: unit is right for a per-unit registry; placement fields leak scene-level decisions upward into the unit compartment.
- information flow: PDF->assets is right, but the flow's proof (entry bound to plan_row, pdf_sha, real asset sha) is absent, so downstream ASSET-PACK-REVIEW receives unverifiable rows and the maker can self-write status approved.

verdict: change
change: apply r2 unchanged — define the one registry entry shape (id=plan_row, status registered, medium, role, unit, pdf_sha, plan_sha, path, asset_sha256, producer_instance, provenance, measured), drop anchor/scale/alpha/colour/variant/fallback
change: deliverable 1 becomes a content proof (register-entry check: entry once, sha256(path)==asset_sha256, status registered, measured meets V8/V10); jobs.py check stays only as diff-scope proof
change: instance_fill adds may_create_paths for the one new entry and target_files includes the submit note; deliverable 2 test -s plus grep instance_id and plan_row
change: ready_when machine-readable: minted by ASSET-PACK parent, producer child for same plan_row DONE at sha; step 3 readback recomputes sha256 at remote head
