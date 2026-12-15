# BL-ANIMATE deep review r3 — Ravi, 2026-12-15
type: BL-ANIMATE v3 (Noema, version: 3 verified in file, catalog file byte-identical to drafts-wake1248 per diff -q) · method: whole type + r2 + n-1771/n-1773 read, all three deliverable checks run on planted bad/good inputs in /tmp/sz1253r3, exit codes below

## r2 vs v3
r2 change lines vs v3: LANDED rigging moved here, state = named action with intrinsic frame length and fake-user, never bound to scene timeline, playback by unit-JSON anchor + named offset, NEW actions blend with registered model untouched, ready_when BL-MODEL registered AND states[] non-empty, one instance per state above 3 states, HELD on blend_checks in ready_when/Start/done-check, standards_groups [visual, structure], contact-strip review <8 rejects, maker/held/hadi fields, ARC/transcript/tags dropped, hq note in target_files, ASSET-REGISTER handoff. Credit: the fix-pack landed. NOT landed: inputs front matter still only "ASSET-PLAN DONE at sha" hiding the registered-model input, record has no blend_sha at all (the other three types carry one), state names never compared against the states instance_fill, compartment still scene, blend-header check unnamed.

step 1: claim fresh-head first-commit-wins, claimed_by/at before work, placeholders including states resolved from the plan row; nothing states who splits a >3-state row into per-state instances before claim.
step 2: rig here, each state a named fake-user action with intrinsic frames, playback anchored in unit JSON; sound shape, but max_delta and fake_user are maker-reported numbers until the HELD blend_checks probe lands.
step 3: run checks, hand to ASSET-REGISTER, seal, readback, note; readback has no sha-compare command and the record carries no blend sha to compare against anyway.

deliverable 1: blend test -s — planted-fail: plain-text bytes under a .blend name exit 0 (run), empty exit 1; asset_checks blend-file exists unnamed, so the actions file is never opened or header-checked.
deliverable 2: record jq model_sha + states name/frames/max_delta/fake_user — planted-fail: {"states":[{"name":"invented_not_in_plan","frames":0.5,"max_delta":99,"fake_user":true}]} exit 0 (run; invented state name, fractional frames, self-reported motion all pass), static max_delta 0 exit 1, good record exit 0; no blend_sha key exists to tie record to file.
deliverable 3: hq_note grep instance_id — planted-fail: whitespace-only submit note exit 1 (run), id-naming note exit 0; the note need not name the states delivered.

standards: visual V2 real-3D motion quality behind the contact-strip score; structure S2 anchor-plus-named-offset playback now injectable via the structure group and stated in step 2, so stored scene-timeline times are refused by rule, though only the HELD probe can refuse them by check.
deps: BL-MODEL produces the registered model, ASSET-PLAN produces the row states[] with panel cites, ASSET-REGISTER registers the actions blend, VID-BLENDER-RENDER appends the actions downstream.

## Four lenses
category: asset builder, subgroup blender, rig+states bounded by the above-3 split rule — atomic sizing now defensible at bucket 10.
video-agnostic: no video material left; states come from the plan row, timing from unit-JSON anchors, reusable as written.
compartment: scene is still the wrong depth for reusable actions whose playback anchor lives in unit JSON; the asset outlives any one scene.
information flow: PDF->assets label right, flow plan states -> actions blend + record -> register, but invented state names pass and no blend sha flows out, so downstream cannot verify what it appends.

verdict: change
change: record gains blend_sha tied by asset_checks record-sha, deliverable 1 becomes blend-file header check, and state names are compared exactly against the states instance_fill (frames integer >0)
change: inputs front matter names registered model + plan states matching ready_when; compartment moves scene -> unit (anchor depth) or the type states why scene holds
change: step 1 names who mints the per-state split above 3 states; step 3 readback names its sha-compare command
