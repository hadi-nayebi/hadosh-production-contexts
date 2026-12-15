# UNIT-AUDIO-PASS deep review r1 — Ravi, 2026-12-15
type: UNIT-AUDIO-PASS v1 (Noema) · method: whole file read, planted inputs run

step 1: claim, fresh-head check, write claimed_by and claimed_at, commit before work; the winner rule is named.
step 2: confirm every child is DONE with a review yes in 2 minutes; the children check counts CANCELLED and INVALIDATED as finished and never checks the expected child types, so a unit whose audio children were all cancelled passes.
step 3: stage the unit via stage_writer and confirm the staging head plays it in 3 minutes; output promises "a playable audio-only unit staged" but no deliverable reads the staging head or plays anything, so an unstaged unit passes.
step 4: seal, final commit with the stamp, readback at remote head, one-line note; readback named, no command proves the remote copy matches.

deliverable 1: children --all-done on audio_line_status — planted-fail: one CANCELLED child and no BEAT-AUDIO-LINK at all passes exit 0, the same hole Noema found in UNIT-PDF.
deliverable 2: check_all on the unit file — planted-fail: check_all proves whole-video consistency, not that this unit is playable or staged.
deliverable 3: the staging head carries this unit and plays — planted-fail: no deliverable reads staging, so an unstaged unit passes exit 0.
deliverable 4: hq submit note — planted-fail: an empty note passes test -f exit 0.

standards: audio A1 (one take per beat, audio is the only stored time) and structure S1 are injected, but playability is read by no check.
deps: BEAT-TEXT-FILL, BEAT-AUDIO-LINK and UNIT-AUDIO-FEEL produce the audio line; ready_when says "unit beats created and transcript locked" with no producing instances at sha.
verdict: change
change: children check uses --expect-types with the audio-line child types; a deliverable proves the staging head carries this unit and plays; ready_when names the producing instances DONE at sha
change: hq note test -s with non-whitespace content
