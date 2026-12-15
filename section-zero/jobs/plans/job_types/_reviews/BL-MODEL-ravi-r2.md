# BL-MODEL deep review r2 — Ravi, 2026-12-15
type: BL-MODEL v2 (Noema, version: 2 verified in file) · method: whole type + r1 + fix-pack read, both deliverable checks run on planted bad/good inputs in /tmp/sz1228r2, exit codes below

## r1/fix-pack vs v2
r1/fix-pack n-1751 vs v2: LANDED only side_chats roles [builder, reviewer], hq grep, version/trailer v2. NOT landed: geometry-only narrowing (title/step2 still "model; rig if articulates; state list"), blend_checks model probe + provenance --require blend_sha,object,dims,parts,origin + record-sha (deliverable 1 is generic jq), ready_when plan-row producer wording, resolve blend_file/model_record/object_name/panel, standards_groups [visual, structure] (still [visual]), scale/origin standard, found-model S4/S5 branch, 13 arrow mounts V1, ASSET-REGISTER next + readback sha compare, maker_run/held_since/held_minutes/hadi_verdict (grep count 0), hero clay-still review, Context drop transcript/ARC, filter_tags drop. blend_checks.py still absent on disk (ls: No such file), so n-1751 HELD-on-tool gate is also not stated in the type.
Shared shell verdict: v2 is a shell bump, not the fix-pack. The one real gain, hq grep refusing whitespace, is credited; everything that would make the output checkable is still missing, so instances minted on v2 would seal on any-provenance records.

step 1: claim fresh-head first-commit-wins claimed_by/at commit before work, unchanged; still no command or checker named deciding the winner when two claims land, so the race is prose.
step 2: model rig articulates state list vs panel in 8 minutes still bundles geometry, rigging and state enumeration in one atomic job; rig belongs to BL-ANIMATE and states to the ASSET-PLAN row, and no scale/origin standard is named, so two makers produce incompatible objects.
step 3: seal final commit remote readback one-line inbox note, unchanged; readback has no command comparing remote sha to the record, and the next instance (register/review) is not named.

deliverable 1: record jq provenance length>0 — planted-fail: {"provenance":["x"]} with no blend file, object, dims, parts or origin exit 0 (run), string provenance "banana" exit 0, empty provenance exit 1, good full record exit 0, invalid JSON exit 5, missing exit 2; a flat plane, missing object or non-mesh is never opened, and a YAML model record as in n-1751 exits 5, so the check refuses the intended format and passes a content-free one.
deliverable 2: hq_note grep non-space character — planted-fail: whitespace-only note exit 1 and empty note exit 1 (run), good note exit 0, but one-character note "x" passes exit 0 and nothing requires the note or record in target_files, so section 4 exact-target_files can pass omitting both.

standards: visual V1 (13 arrow mounts for local-space rows) and V2 (real 3D, not flat) are in the injected [visual] group but consumed by no check; structure S4/S5 provenance/licence for found models cannot even be injected because standards_groups still lacks structure, and no scale/origin standard id exists yet.
deps: ASSET-PLAN produces the blender row this waits on, but ready_when/inputs name only ASSET-PLAN DONE generically, not a row whose producer is BL-MODEL with panel cite; downstream ASSET-REGISTER and BL-LIGHT-CAMERA need a registered blend that this type never hands to.

## Four lenses
category: asset builder is right, subgroup readiness mislabels production modelling, and step 2 is three jobs (model+rig+states) against the 10-min atomic contract.
video-agnostic: section 2 names Hadi ARC/walkthrough and transcript context inside a reusable type; panel cite and standards are the only context this job needs.
compartment: scene is defensible for one object, but scope has no asset field in instance_fill, so the object identity lives nowhere checkable.
information flow: PDF->assets label is right, yet flow is panel -> (nothing opens the blend) -> record with any provenance; the geometry itself never enters the check chain.

verdict: change
change: land n-1751 BL-MODEL whole: geometry of one object/named part only, rig to BL-ANIMATE, states[] to ASSET-PLAN row, resolve blend_file/model_record/object_name/panel/lead_inbox, ready_when naming the producer row
change: deliverable 1 = blend_checks model probe (flat/coplanar/missing/non-mesh exit 3) + asset_checks provenance --require blend_sha,object,dims,parts,origin + record-sha; until blend_checks.py exists state instances HELD on it, never passed on jq
change: standards_groups [visual, structure], scale/origin visual standard, found-model S4/S5 branch, V1 arrow mounts for local-space rows, drop ARC/transcript context and transcript-or-pdf-ready tag, add maker_run/held_since/held_minutes/hadi_verdict, hero clay-still non-maker score, hq note and record required in target_files
