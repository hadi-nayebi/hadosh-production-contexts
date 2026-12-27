# KIT-TEXT-FACING evidence

Route: a unit declares label facing in `spec/<unit>-facing.json` (the shape
`unit6-build/spec-pending/u6-facing.json` already carries). `kit/build_unit.py`
layer `L6e_facing` (after camera children, before grid) validates the
declaration with `kit/asset_place.py:facing_plan` and adds one Damped Track
constraint, track axis TRACK_Z, target the shot camera, on each declared
label's editable override (`asset_place.apply_facing`). Rotation only:
location and scale keys are untouched, and `verify_facing` judges evaluated
location/scale against the spec composition plus the +Z-to-camera angle.
No facing file = no-op; Units 1-5 and the live Unit 6 spec declare none
(evidence.log), so their builds are unchanged. Merge of the declaration
into `unit6-build/spec/` (with the owner/status text cleaned of its pending
TODO) belongs to the Unit 6 GEN merge; this job proves it as an overlay.

Live declaration: 11 census labels get the constraint, 31 engraved FONT do
not (evidence.log, test_text_facing.log). Engraved rotation stays keyed in
anim; the plan refuses a declared object that is census-engraved, non-FONT,
missing from layout, duplicated, under a wrong method, omitted from the
list while census-labelled, or also carrying anim rotation channels.

Intended difference (REV-U6-SPEC-FONT-ROT archive): reference labels are
exactly screen-parallel (R_label = R_camera); Damped Track TRACK_Z deviates
4.237-21.429 deg at first drawn, max 25.007 deg (evidence.log). That delta
is intended, not a rotation match: the overlay
(`spec-overlay/intended-differences.json`) declares one entry per label,
channel rotation, kind intended, span first-drawn to scope end 1319, so the
Unit 6 compare judges translation/scale/presence/colour against the
reference and rotation against the camera direction. The live compare must
consume those rotation entries at merge; until then they are declaration
data in the overlay only, and no rotation-vs-reference match is claimed.

Proof owed: no Blender session was taken (Unit 4 chunk priority). The
in-session proof is `verify_facing` at the next Unit 6 GEN build: exactly
one canonical constraint per label, none on undeclared objects, +Z angle
and world-fixed location/scale at the proof frames. Dry-run and preflight
judge the declaration and layer wiring in plain Python only; they do not
prove Blender evaluates Damped Track as declared.

Commands (cwd PROJ = ~/workspace/projects/section-zero-blender):
- `python3 work/kit-text-facing/evidence.py` -> evidence.log
- `python3 kit/test_text_facing.py` -> test_text_facing.log
- `python3 kit/dryrun_build.py unit6-build/spec --range 1-702` -> dryrun-u6-baseline.log (before, no facing layer)
- `python3 kit/dryrun_build.py work/kit-text-facing/spec-overlay --range 1-702` -> dryrun-u6-overlay.log
- `python3 kit/dryrun_build.py --selftest` -> dryrun-selftest.log (both facing plants PASS; the one failure is live arrow_layer ID-collection sites from the concurrent U5 arrow job, not facing)
- preflight static pass on the overlay -> preflight-overlay.log (L6e row ok; global rows are pre-existing arrow-layer/preflight classification debt, owners KIT-PREFLIGHT-* jobs, none naming facing)
