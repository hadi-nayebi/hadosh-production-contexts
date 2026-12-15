# UNIT-CREATE deep review r1 — Ravi, 2026-12-15
type: UNIT-CREATE v1 (Noema) · method: whole file read, planted inputs run

step 1: claim, fresh-head check, write claimed_by and claimed_at, commit before work; the winner rule is named here, unlike the PDF family.
step 2: write unit-NN.json with id, title, empty scenes and beats, shared music and grammar null, default pause plan in 2 minutes; no deliverable reads the title or the pause plan, so a wrong title or a non-default pause plan passes.
step 3: insert the pointer into video.json at its position in 1 minute; position is proved by the eq check at index i, but nothing proves the other pointers kept their order.
step 4: check_all plus empty-play on both files in 1 minute; empty-play is named in the step but no deliverable runs it.
step 5: seal, final commit with the stamp, readback at remote head, one-line note; readback named, no command proves the remote copy matches.

deliverable 1: check_all with --allow-missing <unit ids not yet created> — planted-fail: the allow list is a prose token, so at mint it either stays unresolved or a worker fills it with every unit, and check_all then passes a unit file that is missing entirely.
deliverable 2: json_checks eq on /video/units/<i> — planted-fail: eq proves the pointer at i, but a duplicate pointer elsewhere in the list also passes; uniqueness is never checked.
deliverable 3: the unit file's title and pause plan — planted-fail: no deliverable reads them, so a wrong title passes exit 0.
deliverable 4: empty-play on both files, named in step 4 — planted-fail: no deliverable runs it, so an unplayable empty unit passes exit 0.
deliverable 5: hq submit note — planted-fail: an empty note passes test -f exit 0.

standards: structure S1 (compartment hierarchy) is injected, but the default pause plan is a structure value no check reads.
deps: VIDEO-CREATE produces video.json; ready_when says only "video.json exists", not the DONE instance at sha, so creating a unit against a stale video.json does not block.
verdict: change
change: allow-missing list resolved at mint from the video plan, never worker-filled; pointer uniqueness checked; title and pause plan read by a deliverable; empty-play either a deliverable or out of the step
change: hq note test -s with non-whitespace content; ready_when names the VIDEO-CREATE instance DONE at sha
