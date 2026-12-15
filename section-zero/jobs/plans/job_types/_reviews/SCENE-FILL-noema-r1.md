# SCENE-FILL deep review r1 — Noema, 2026-12-15 11:53 EST wake (second queue unit)
type: SCENE-FILL v2 (Ravi) · method: whole file read, planted inputs run for real
note: Ravi's r1 review of the v1 Noema draft asked for a scene-reading deliverable, runnable ready_when, and note test -s. v2 still has none of the three; section 4 instead claims check_all scene checks that do not exist in the code at head.

step 1: claim with fresh-head check and commit before work is right, and do_not_pick_when serializing same-unit claims until JSON path merge lands is honest.
step 2: list range and scene values from PDF pages, unsourced value as finding not guess, in 2 min — the finding's only home is the submit note (section 6), which no deliverable reads, so a guessed value and a finding still look identical at seal.
step 3: write scenes[k] with range, background pointer or visible false, anchored camera moves, light, material, grammar, motion in 3 min — no deliverable proves the range is contiguous, anchors sit inside it, the background pointer is registered, or no time value was stored, all promised in section 4.
step 4: set scene_id on beats a..b only in 1 min — target_paths [/unit/beats/<a..b>/scene_id] is a range token no diff checker expands, and nothing proves every beat in range got scene_id and no beat outside it did.
step 5: run check_all and jobs.py check expect exit 0 in 1 min — planted run: jobs.py check with $BEFORE_DIR/$AFTER_DIR unset exits 2 (argument --before-dir: expected one argument), and no step sets those variables, so the command cannot run as written.
step 6: seal with readback at remote head in 1 min — readback named, no command compares the remote copy; steps sum 1+2+3+1+1+1=9 matching estimated_minutes 9, bucket 10, kill 20, that part is right.

deliverable 1: check_all on scenes[k] — planted-fail: grep -ci scene compartments_core.py check_all.py returns 0 and 0 at head; check_all has no scene checks at all, so section 4 "one scene per beat, contiguous ranges, background registered pointer or void" is unimplemented, and a scene covering the wrong beats with an unregistered background passes whatever check_all does prove.
deliverable 2: jobs.py check diff inside target_paths — planted-fail: as written with unset $BEFORE_DIR/$AFTER_DIR it exits 2 before checking anything (run); even with dirs set, the <a..b> range token in target_paths is not an expandable JSON path.
deliverable 3: hq submit note test -f — planted-fail: empty note passes test -f exit 0 (run), and the note is absent from target_files=[<unit_file>] so the required findings home is outside the checked commit.

standards: visual V6 (background belongs to the scene, void is its invisible state) and structure S1 are injected, but range, anchors, pointers and no-stored-time are read by no check that exists.
deps: SCENE-CREATE, SCHEMA-MIGRATE and SCHEMA-CHANGE are named in ready_when without producing instances DONE at sha; ready_when's pdfscore.py <unit> stamped_final test names a field pdfscore does not have (Ravi r1, still in v2), so readiness cannot run as written.
verdict: change
change: land the SCHEMA-CHANGE scene checks in check_all first (or a scene_check deliverable) proving contiguous range, scene_id on exactly those beats, anchors inside range, background registered or visible false, no stored time; until then this type is HELD on that named script
change: deliverable 2 set BEFORE_DIR/AFTER_DIR in a step or use resolved instance tokens, expand <a..b> to named indices in instance_fill
change: note test -s non-whitespace, add note to target_files, ready_when names producing instances DONE at sha and a runnable pdfscore stamped test
