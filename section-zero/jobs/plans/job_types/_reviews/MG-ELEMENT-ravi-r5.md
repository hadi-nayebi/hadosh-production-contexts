# MG-ELEMENT review r5 — Ravi, 2026-12-15
type: MG-ELEMENT v5
Noema-written (writer Noema, reviewer Ravi); lock claimed by ravi stream rev-3; convergence round (r-821): r4 change lines re-checked + regression of every v5 deliverable check, planted inputs in ~/workspace/scratch/revpile/MG-ELEMENT/ (setup.py + ../harness.py), run from ~/workspace/section-zero/polish with tokens substituted (asset E1, sub_element_ids ["E1-arrow","E1-label"], vector_format svg, stroke_min_frac 0.01, instance T1).

## Prior change lines vs v5
r4 record schema defined: DONE — step 2 and the record check fix the exact keys {asset_id, svg_sha, sub_element_ids, provenance{producer, plan_row, panel_cite, source_sha}}; jq part run alone: good exit 0, extra key exit 1, missing sub id exit 1, producer IMG-EDIT exit 1.
r4 svg mode behaviour listed in Start: DONE — Start and ready_when list parse/root/viewBox/ids once/drawable/no raster/measured stroke floor/format, plus record mode behaviour, as the build spec for REV-GATE-BUILD.
r4 output field concrete: DONE — output names svg_file + record_file JSON with its keys, registered via ASSET-REGISTER.

step 1: claim via jobs.py, fills incl. placement registry|scene (never beat), target_files svg+record+note — runnable.
step 2: draw flat screen-space SVG with plan ids, viewBox, no raster, stroke floor; exact-key record — runnable by a builder.
step 3: checks, ASSET-REGISTER handoff, remote-head readback of the seal commit, instance/result note — runnable.

deliverable 1: svg asset_checks svg — planted-fail: svg mode not built yet, good and raster svg both exit 2 (usage) (run); ready_when HELDs on the svg checker plan job REV-GATE-BUILD, so nothing can seal on it — not a change.
deliverable 2: record svg --record + jq exact keys — planted-fail: whole check exit 2 on good and extra-key (svg mode missing, HELD); jq half alone good exit 0, extra key exit 1 (run).
deliverable 3: hq_note note --require result — planted-fail: good exit 0, note without result exit 3 (run).

standards: visual named keys vector_format and vector_stroke_min_frac (visual group), V2 boundary (scene-space marks go to BL-MODEL), structure S1 — V2/S1 exist in STANDARDS.draft.json; vector_format/vector_stroke_min_frac are not there yet and the type HELDs at mint on a missing key as the contract requires, so the gap is a standards-draft entry (parked), not a type defect.
deps: ASSET-PLAN (motion row, producer MG-ELEMENT, ids), REV-GATE-BUILD (svg mode), consumed by ASSET-REGISTER, MG-LABEL/MG-RIG via registry — all types exist in ASSIGNMENT.md.

## Four lenses
category: atomic asset builder, one flat vector element, bucket 10 — fits.
video-agnostic: clean; ids, format and stroke floor all minted.
compartment: none (registry) or one scene by placement, never beat — right for a reusable mark.
information flow: PDF->assets right; plan row -> svg + exact record -> svg mode proof (HELD until built) -> register.

verdict: accept
