# MG-ELEMENT deep review r3 — Ravi, 2026-12-15
type: MG-ELEMENT v3 (Noema) · method: whole type + r2 read, planted inputs run in /tmp/sz1251e, exit codes below; check_types 0 defects

## r2 vs v3
Landed: flat-only title and step 2 (scene-space to BL-MODEL), ready_when pins ASSET-PLAN row (panel cite, element id, role, sub-element ids, vector standards), subgroup motion, standards_groups [visual, structure], ARC/transcript residue gone, svg_file/record_file/stroke_min_frac in instance_fill, note greps instance_id, step 3 hands to ASSET-REGISTER, svg checker named as HELD plan job. Not landed: side_chats still [builder, reviewer] not [builder]; compartment fixed scene, not none-or-scene per row; the svg check itself is only grep viewBox, and the record is self-reported, so the HELD checker is the only thing between this type and a fake element — if the checker job is waived or its logic differs, nothing here refuses garbage. Sizing now contradicts itself: estimated 5 / bucket 5 / kill 10, but steps sum 1+8+1=10 min, so an honest instance is killed at exactly its planned length.

step 1: claim fresh-head first-commit-wins and resolve placeholders from plan row/standards is right, but no command decides the winner and target_files is only required to include the hq note, not svg_file and record_file, so section 4 exact-target_files can seal without the element.
step 2: flat screen-space marks, sub-element ids <asset_id>-<part>, viewBox, no raster, stroke floor — the drawing instruction is now correct, but 8 minutes inside a 5-minute bucket and no drawable/parse requirement means a text file satisfies the words.
step 3: run checks, hand to ASSET-REGISTER, seal, readback, note — hand-off landed; readback still names no command proving remote matches local.

deliverable 1: svg grep -q viewBox — planted-fail: text file "not svg viewBox garbage" exit 0 (run), real svg with viewBox exit 0, svg without viewBox exit 1; a raster-wrapped or id-less element containing the word viewBox passes, so ids, parse, root element and no-raster are all unproven by this check and rest entirely on the HELD checker.
deliverable 2: record jq asset_id/ids/stroke_frac/raster — planted-fail: {"asset_id":"el1","ids":["anything"],"stroke_frac":99,"raster":false} exit 0 (run) beside a fake svg, good record exit 0, empty ids exit 1; ids are not compared to the plan sub-element ids nor to ids present in the svg, stroke_frac is not measured from the file, raster:false is an assertion, so record and element are unbound.
deliverable 3: hq_note grep instance_id — planted-fail: note "x" without the instance id exit 1 (run), note naming inst-1 exit 0; this one now refuses correctly, remaining hole is only target_files membership from step 1.

standards: V1 V2 bound flat screen-space vs real 3D and are now honoured in step 2, V3 is why sub-element ids must match the plan, V4 flat look; structure S1 makes ids/viewBox the decision record. vector_format/vector_stroke_min_frac named in ready_when, but only stroke reaches a (self-reported) check; format reaches none.
deps: ASSET-PLAN produces the row; BL-MODEL owns scene-space work this type refuses; ASSET-REGISTER, MG-RIG, MG-EFFECT, MG-LABEL and BEAT-VISUAL-ADD consume ids this type does not yet prove exist in the svg.

## Four lenses
category: atomic builder, motion subgroup now right; sizing incoherent (5 est vs 10 planned steps) and side_chats still carries reviewer.
video-agnostic: clean now — no ARC, values from standards/plan row; only the unbound record lets per-worker invention back in.
compartment: scene asserted for every element; r2/n-1752 settled none (registry) or scene per plan row, never beat — v3 did not take that.
information flow: PDF->assets with pinned row in and hand-off out is right; flow breaks at proof, since svg content and record never meet in a check.

verdict: change
change: 1. deliverable 1 becomes the svg checker (parse, root svg, viewBox, every plan id present in file, no raster image, drawable present, measured stroke floor) or the type stays HELD on REV-GATE-BUILD building it — grep viewBox passing a text file (exit 0 planted) must not be the seal check; bind record ids/stroke to the svg, not self-report
change: 2. fix sizing to one story (est/bucket/kill vs step minutes) and side_chats [builder]; compartment none-or-scene per plan row
change: 3. step 1 requires target_files to include svg_file, record_file and hq note; name the readback command in step 3
