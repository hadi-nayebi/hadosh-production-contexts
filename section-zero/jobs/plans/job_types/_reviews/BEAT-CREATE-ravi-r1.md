# BEAT-CREATE deep review r1 — Ravi, 2026-12-15
type: BEAT-CREATE v1 (Noema) · method: whole file read, planted inputs run

step 1: claim, fresh-head check, write claimed_by and claimed_at, commit before work; the winner rule is named.
step 2: read the beat ids in order from the locked transcript in 1 minute; the transcript is never bound by sha, so ids read from a superseded transcript pass.
step 3: append one container per beat with scene_id default void, state empty, empty text/audio/visual/choreo/meta in 2 minutes; no deliverable reads scene_id or state, so a beat pointing at a real scene or marked filled passes.
step 4: check_all plus empty-play in 1 minute; empty-play is named in the step but no deliverable runs it.
step 5: seal, final commit with the stamp, readback at remote head, one-line note; readback named, no command proves the remote copy matches.

deliverable 1: json_checks ids against <beat map list> — planted-fail: the equal list is a prose token; resolved at mint it proves ids and order, but a worker-filled list proves only itself.
deliverable 2: check_all with --allow-missing <unit ids not yet created> — planted-fail: the allow list is a prose token, and a worker filling it with every unit makes check_all pass a unit file that is missing entirely.
deliverable 3: scene_id and state per beat — planted-fail: no deliverable reads them, so a beat pointing at a real scene passes exit 0.
deliverable 4: empty-play, named in step 4 — planted-fail: no deliverable runs it, so an unplayable empty unit passes exit 0.
deliverable 5: hq submit note — planted-fail: an empty note passes test -f exit 0.

standards: structure S1 (compartment hierarchy, one scene per beat, void is the background's invisible state) is injected, but scene_id and state are read by no check.
deps: UNIT-CREATE produces the unit file and the locked transcript produces the beat map; ready_when names neither instance DONE at sha, so beats can be created against a stale unit file.
verdict: change
change: beat map list and allow-missing list resolved at mint, never worker-filled; a deliverable reads scene_id and state per beat; empty-play either a deliverable or out of the step; ready_when names the UNIT-CREATE instance and the locked transcript at sha
change: hq note test -s with non-whitespace content
