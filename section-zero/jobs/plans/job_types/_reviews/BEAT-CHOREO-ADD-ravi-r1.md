# BEAT-CHOREO-ADD deep review r1 — Ravi, 2026-12-15
type: BEAT-CHOREO-ADD v1 (Noema) · method: whole file read, planted inputs run

step 1: claim, fresh-head check, write claimed_by and claimed_at, commit before work; the winner rule is named.
step 2: choose target, kind and anchor word from the panel, check pulse spacing against the previous pulse in the unit, in 2 minutes; the spacing rule lives only in this step, so two pulses 0.1 seconds apart pass every deliverable.
step 3: write the item with off and duration by standard name, no element or audio field changes, in 2 minutes; steps sum 7 against estimated_minutes 6.
step 4: run check_all and jobs.py check, expect exit 0 on both, in 1 minute; the second check reads shell variables no step sets.
step 5: seal, final commit with the stamp, readback at remote head, one-line note; readback named, no command proves the remote copy matches.

deliverable 1: check_all on the unit file — planted-fail: check_all proves whole-video consistency, not that the target element exists on this beat, the anchor word is in this beat's words, or the duration standard name is real; a pulse on a nonexistent element passes exit 0.
deliverable 2: jobs.py check with --before-dir $BEFORE_DIR --after-dir $AFTER_DIR — planted-fail: the check reads two shell variables no step sets, so the command cannot run as written.
deliverable 3: hq submit note — planted-fail: an empty note passes test -f exit 0.

standards: visual V6 (background belongs to the scene) and structure S1 are injected, but pulse spacing and duration names are read by no check.
deps: BEAT-VISUAL-ADD, SCHEMA-MIGRATE and SCHEMA-CHANGE are named in ready_when; the producing instances at sha are not named.
verdict: change
change: deliverable reads the choreo item and proves target element on this beat, anchor word in this beat, off and duration names in standards, pulse spacing at least the standard minimum, and only this path changed (diff-scope); estimate equals step sum; ready_when names producing instances DONE at sha
change: hq note test -s with non-whitespace content
