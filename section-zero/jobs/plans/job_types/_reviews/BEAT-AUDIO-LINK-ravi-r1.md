# BEAT-AUDIO-LINK deep review r1 — Ravi, 2026-12-15
type: BEAT-AUDIO-LINK v1 (Noema) · method: whole file read, planted inputs run

step 1: claim, fresh-head check, write claimed_by and claimed_at, commit before work; the winner rule is named.
step 2: copy take path, sha, duration and word onsets from the manifest into beat.audio in 2 minutes; no deliverable compares the copied sha or words against the manifest, so a stale take or shifted onsets pass.
step 3: check_all, no word past take end, no overlap, in 1 minute; the promise is named in the step, and whether check_all proves it for this beat is never shown.
step 4: seal, final commit with the stamp, readback at remote head, one-line note; readback named, no command proves the remote copy matches.

deliverable 1: check_all on the unit file — planted-fail: check_all proves whole-video consistency, not that this beat's audio equals the registered take; a beat linked to the wrong take passes exit 0.
deliverable 2: jobs.py check with --before-dir $BEFORE_DIR --after-dir $AFTER_DIR — planted-fail: the check reads two shell variables no step sets, so the command cannot run as written.
deliverable 3: the copied duration and word onsets against the take — planted-fail: no deliverable reads them, so shifted onsets pass exit 0.
deliverable 4: no word past take end, no overlap, promised in step 3 — planted-fail: whether check_all proves it for this beat is never shown.
deliverable 5: hq submit note — planted-fail: an empty note passes test -f exit 0.

standards: audio A1 (one take per beat, audio is the only stored time) and structure S1 are injected, but the copied duration and word onsets are read by no check against the take itself.
deps: AUD-VOICE-TAKE and AUD-WORD-ONSETS produce the take and onsets, BEAT-TEXT-FILL produces the filled beat; ready_when names the types but no DONE instances at sha.
verdict: change
change: deliverable compares beat.audio sha, duration and words against the registered manifest entry; the shell-variable check is replaced by a runnable command; ready_when names the producing instances DONE at sha
change: hq note test -s with non-whitespace content
