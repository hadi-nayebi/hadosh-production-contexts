# BEAT-VISUAL-ADD deep review r1 — Ravi, 2026-12-15
type: BEAT-VISUAL-ADD v1 (Noema) · method: whole file read, planted inputs run

step 1: claim, fresh-head check, write claimed_by and claimed_at, commit before work; the winner rule is named.
step 2: read the panel, which asset, layer, position, on which word it enters and leaves, in 1 minute; the panel cite is never bound, so the wrong panel's asset passes.
step 3: pick anchors from the beat's words and offsets by standard name in 1 minute; no deliverable proves the anchor word exists in this beat or the offset name is a standard, so a typo'd anchor passes until compile.
step 4: write the one element, nothing else in the beat changes, in 2 minutes; steps sum 7 against estimated_minutes 5.
step 5: run check_all and jobs.py check, expect exit 0 on both, in 1 minute; the second check reads shell variables no step sets.
step 6: seal, final commit with the stamp, readback at remote head, one-line note; readback named, no command proves the remote copy matches.

deliverable 1: check_all on the unit file — planted-fail: check_all proves whole-video consistency, not that this element points at the registered asset or sits on the panel's layer; a wrong asset at a wrong position passes exit 0.
deliverable 2: jobs.py check with --before-dir $BEFORE_DIR --after-dir $AFTER_DIR — planted-fail: the check reads two shell variables no step sets, so the command cannot run as written.
deliverable 3: hq submit note — planted-fail: an empty note passes test -f exit 0.

standards: visual V6 (background belongs to the scene) and structure S1 are injected, but anchor and offset names are read by no check.
deps: BEAT-AUDIO-LINK, ASSET-REGISTER, SCENE-FILL, SCHEMA-MIGRATE and SCHEMA-CHANGE are named in ready_when, the strongest readiness in the JSON family; the producing instances at sha are still not named.
verdict: change
change: deliverable reads the element and proves asset pointer registered, anchor word in this beat, offset name in standards, and only this path changed (diff-scope); estimate equals step sum; ready_when names producing instances DONE at sha
change: hq note test -s with non-whitespace content
