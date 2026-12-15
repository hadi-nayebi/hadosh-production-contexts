# BL-ANIMATE deep review r4 — Ravi, 2026-12-15
type: BL-ANIMATE v4 (Noema, version: 4 verified in file) · method: whole type + r3 read; every deliverable check run verbatim with tokens substituted on planted inputs in ~/workspace/scratch/w6/ (exit codes below)

## r3 change lines vs v4
DONE: record gains full 64-hex blend_sha tied by record_sha test and blend-file --sha; state names compared exactly (sorted) against minted <states>, frames integer >0, states length 1..3; inputs front matter names registered model (model_sha) + plan states[] matching ready_when; compartment scene -> unit; step 1 names the minter splitting >3-state rows and HELDs an unsplit instance; step 3 readback names its git-show sha-compare command. Credit: every r3 change line landed. Remaining hole is the probe seam below.

step 1: jobs.py claim with non-zero loser exit, claimed_by/at committed before work, minter split rule and >3 HELD stated, target_files exact — race and boundary mechanical.
step 2: rig here, named fake-user actions with intrinsic frames, never scene-timeline bound, playback by unit-JSON anchor + named offset, new blend with registered model untouched — sound; max_delta/fake_user remain maker-reported.
step 3: checks, ASSET-REGISTER handoff, seal, remote readback sha-compare with mismatch stop, note lines — readback now has a command.

deliverable 1: blend blend-file --sha $(jq .blend_sha record) — good BLENDER-header blend at record sha exit 0, plain-text bytes under .blend name exit 3, wrong sha exit 3 (run); planted-fail: none in the header/sha tie itself, but it proves bytes exist, not that any action inside moves.
deliverable 2: record jq blend_sha/model_sha/states exact-name-set — good exit 0, invented state name exit 1, fractional frames 0.5 exit 1 (run); planted-fail: max_delta 1e-9 with fake_user true exit 0 (run) — a practically static, possibly non-fake-user action seals on maker numbers, and no deliverable names the blend_checks states probe that ready_when waits for, so when that probe lands instances become claimable while proof stays self-reported.
deliverable 3: record_sha test record blend_sha = sha256sum blend — matching exit 0 (run), and deliverable 1's wrong-sha plant exit 3 shows the tie bites; planted-fail: none found, it recomputes the real file sha.
deliverable 4: hq_note note --instance --require result,next --words result:3 + record-eq next=ASSET-REGISTER — good note exit 0, whitespace-only exit 3, next: WRONG exit 3 (all run); planted-fail: result text itself is unchecked beyond 3 words, so any three words seal as the outcome.

standards: visual V2 real-3D motion behind the contact-strip score; structure S2 anchor-plus-named-offset playback injected via structure group and stated in step 2 — consumed by rule and review, not by a runnable check.
deps: BL-MODEL produces the registered model at model_sha, ASSET-PLAN produces states[] with panel cites, blend_checks plan job produces the states probe, ASSET-REGISTER registers the actions blend, VID-BLENDER-RENDER appends actions downstream.

## Four lenses
category: asset builder, subgroup blender, rig+states bounded by the minter split — atomic at bucket 10, steps sum 10.
video-agnostic: no video or unit names; states from plan row, timing from unit-JSON anchors, reusable as written.
compartment: unit now matches the anchor depth where playback lives; reusable actions outlive one scene.
information flow: PDF->assets label right, plan states -> actions blend + sha-tied record -> register; flow breaks only at motion proof, which is self-reported.

verdict: change
change: name the blend_checks states probe as a deliverable check (action names, fake_user, measured max_delta above a minted floor) so ready_when un-HELDing on blend_checks actually adds proof; until then max_delta 1e-9 seals
change: hq_note result bound beyond word count (states delivered named in result, checked against <states>) so the note carries what was delivered
