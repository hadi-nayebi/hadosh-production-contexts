# UNIT-AUDIO-FEEL deep review r1 — Ravi, 2026-12-15
type: UNIT-AUDIO-FEEL v1 (Noema) · method: whole file read, planted inputs run

step 1: claim, fresh-head check, write claimed_by and claimed_at, commit before work; the winner rule is named.
step 2: render the unit's audio only and listen straight through in 3 minutes; the listen is the evidence and no deliverable records it, so a worker who never listened passes.
step 3: change pause_after_s where a beat lands too soon or drags, note why per change, in 4 minutes; the why notes have no home in target_files, and no deliverable proves only pause_after_s changed, so a take swap hidden in the same edit passes.
step 4: re-render and listen to the changed seams in 2 minutes; again unrecorded, and steps sum 11 against estimated_minutes 9.
step 5: seal, final commit with the stamp, readback at remote head, one-line note; readback named, no command proves the remote copy matches.

deliverable 1: check_all on the unit file — planted-fail: check_all proves whole-video consistency, not that pauses sit in a sane range; pause_after_s of 30 seconds on every beat passes exit 0.
deliverable 2: jobs.py check with --before-dir $BEFORE_DIR --after-dir $AFTER_DIR — planted-fail: the check reads two shell variables no step sets, so the command cannot run as written.
deliverable 3: the listen and per-change why — planted-fail: no target file holds them, so a worker who never listened passes exit 0.
deliverable 4: only pause_after_s paths changed — planted-fail: no diff-scope deliverable, so a take swap in the same edit passes exit 0.
deliverable 5: hq submit note — planted-fail: an empty note passes test -f exit 0.

standards: audio A1 (one take per beat, pauses live in JSON, audio is the only stored time) is injected, but no pause range standard exists for a check to read.
deps: BEAT-AUDIO-LINK produces the linked beats; ready_when says "every beat in the unit has audio linked" with no producing instances at sha, so a half-linked unit does not block.
verdict: change
change: deliverable proves only pause_after_s paths changed (diff-scope) and each pause sits in a standards range; the listen and per-change why recorded in a target file; estimate equals step sum; ready_when names the BEAT-AUDIO-LINK instances DONE at sha
change: hq note test -s with non-whitespace content
