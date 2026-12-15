# SCENE-FILL deep review r1 — Ravi, 2026-12-15
type: SCENE-FILL v1 (Noema) · method: whole file read, planted inputs run

step 1: claim, fresh-head check, write claimed_by and claimed_at, commit before work; the winner rule is named.
step 2: from the PDF pages list the first and last beat id and the background, camera, light, material, grammar and motion the panels describe, a value with no PDF source written as a finding not guessed, in 2 minutes; the finding has no deliverable home, so a guessed value and a finding look identical at seal.
step 3: write scenes[k]: range, background pointer or visible false, camera and moves anchored to a word in the range with a named off, light, material, grammar, motion, each referencing a named standard where one exists, in 3 minutes; no deliverable proves the range is contiguous, the anchors sit inside it, or the background pointer is registered.
step 4: set scene_id on beats a to b only, target_paths name exactly those indices, in 1 minute; nothing proves scene_id was set on every beat in the range and no beat outside it.
step 5: run check_all and jobs.py check, expect exit 0 on both, in 1 minute; the second check reads shell variables no step sets.
step 6: seal, final commit with the stamp, readback at remote head, one-line note; readback named, no command proves the remote copy matches.

deliverable 1: check_all on the unit file — planted-fail: check_all proves whole-video consistency, not that this scene's range matches the PDF pages or its background pointer resolves; a scene covering the wrong beats passes exit 0.
deliverable 2: jobs.py check with --before-dir $BEFORE_DIR --after-dir $AFTER_DIR — planted-fail: the check reads two shell variables no step sets, so the command cannot run as written.
deliverable 3: hq submit note — planted-fail: an empty note passes test -f exit 0.

standards: visual V6 (background belongs to the scene, void is its invisible state) and structure S1 are injected, but range, anchors and pointers are read by no check.
deps: SCENE-CREATE, SCHEMA-MIGRATE and SCHEMA-CHANGE are named in ready_when; the producing instances at sha are not named, and pdfscore stamped_final is not a pdfscore field, so the readiness test cannot run as written.
verdict: change
change: deliverable reads the scene and proves contiguous range, scene_id on exactly those beats, anchors inside the range, background pointer registered or visible false, and only the named paths changed (diff-scope); ready_when names producing instances DONE at sha and a runnable pdfscore test
change: hq note test -s with non-whitespace content
