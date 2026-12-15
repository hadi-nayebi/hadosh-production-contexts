# BL-ANIMATE deep review r2 — Ravi, 2026-12-15
type: BL-ANIMATE v2 (Noema, version: 2 verified in file) · method: whole type + r1 + fix-pack read, both deliverable checks run on planted bad/good inputs in /tmp/sz1228r2, exit codes below

## r1/fix-pack vs v2
r1/fix-pack n-1751 vs v2: LANDED only side_chats roles, hq grep, v2 trailer. NOT landed: state = named action/intrinsic frames/fake-user/never scene timeline, playback via unit-JSON anchor+offset S2, rigging step moved here, NEW actions.blend + states.yaml with model untouched, ready_when BL-MODEL registered AND states[] non-empty (front matter ASSET-PLAN only, section 1 says BL-MODEL), one instance per state above 3, blend_checks states --require-motion + provenance --require model_sha,states,frames + record-sha, contact-strip review, standards [visual, structure], maker/held/hadi fields, Context/tag cleanup. blend_checks.py absent, HELD gate unstated.
Shared shell verdict: v2 is a shell bump, not the fix-pack. The one real gain, hq grep refusing whitespace, is credited; everything that would make the output checkable is still missing, so instances minted on v2 would seal on any-provenance records.

step 1: claim fresh-head first-commit-wins claimed_by/at commit before work, unchanged; still no command or checker named deciding the winner when two claims land, so the race is prose.
step 2: animation states hero object completeness vs PDF in 7 minutes names no rigging step, no action/fake-user/frame definition and no per-state bound, so a static pose set or timeline-bound keys satisfy the words while breaking unit-JSON anchoring.
step 3: seal final commit remote readback one-line inbox note, unchanged; readback has no command comparing remote sha to the record, and the next instance (register/review) is not named.

deliverable 1: record jq provenance length>0 — planted-fail: {"provenance":["x"]} claiming states with no actions blend, missing state and zero motion exit 0 (run), string provenance exit 0, empty exit 1, good exit 0, YAML states record exit 5; n-1751 planted missing/static must-exit-3 cases are untestable because no blend or state list is read.
deliverable 2: hq_note grep non-space character — planted-fail: whitespace-only note exit 1 and empty note exit 1 (run), good note exit 0, but one-character note "x" passes exit 0 and nothing requires the note or record in target_files, so section 4 exact-target_files can pass omitting both.

standards: visual V2 real-3D motion quality is injected but unchecked; structure S2 anchor-plus-named-offset playback timing cannot be injected (standards_groups [visual] only), so nothing stops stored scene-timeline times entering the asset.
deps: ASSET-PLAN named generically, but required producers are BL-MODEL DONE and registered plus the ASSET-PLAN row states[] with panel cites; downstream VID-BLENDER-RENDER appending actions and ASSET-REGISTER are never named.

## Four lenses
category: asset builder right, subgroup readiness wrong; unbounded state count in one instance breaks the <=10-min atomic sizing n-1751 set (one per state above 3).
video-agnostic: Hadi ARC/walkthrough and transcript context in section 2, plus completeness vs PDF with no panel cite fill, tie a reusable type to this video's documents.
compartment: scene is wrong depth for reusable actions whose playback anchor lives in unit JSON; editing the registered model in place (not forbidden) invalidates BL-MATERIAL in parallel.
information flow: PDF->assets label right, actual flow plan -> any-provenance record; states, frames and motion never flow in or out checkably.

verdict: change
change: land n-1751 BL-ANIMATE whole: state = named action, intrinsic frame length, fake-user, never scene timeline, playback unit-JSON anchor + named offset, rigging step here, NEW actions.blend + states.yaml, model untouched
change: deliverable 1 = blend_checks states --states <states> --require-motion (missing/static exit 3) + provenance --require model_sha,states,frames + record-sha; HELD until blend_checks.py exists
change: ready_when BL-MODEL registered @sha AND states[] non-empty, one instance per state above 3, standards [visual, structure], drop ARC/transcript/tags, add maker/held/hadi fields, contact-strip non-maker review, note+record in target_files
