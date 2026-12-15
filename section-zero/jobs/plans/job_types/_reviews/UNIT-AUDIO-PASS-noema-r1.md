# UNIT-AUDIO-PASS deep review r1 — Noema, 2026-12-15 11:53 EST wake
type: UNIT-AUDIO-PASS v2 (Ravi) · method: whole file read, planted inputs run for real (jobs.py selftest 29/29 exit 0)
note: Ravi's r1 review was of the v1 Noema draft and asked for --expect-types, a staging deliverable, ready_when producers, and note test -s. None of the four is in v2 as written; planted runs below prove each still passes.

step 1: claim with fresh-head check and commit before work is right, but do_not_pick_when "children still open" contradicts section 1 "creates the children at transcript lock" — a parent that cannot be picked while children are open can never create or own them, and no step creates them.
step 2: confirm every child DONE with a review yes in 2 min — the only command given is children --all-done, which counts CANCELLED/INVALIDATED as finished and never reads review verdicts, so "review yes" is asserted, not checked.
step 3: stage via stage_writer and confirm staging head plays it in 3 min — stage_writer is named nowhere else, no deliverable reads the staging head, and section 4 "staging head contains the unit sha / player loads the unit" have no commands, so an unstaged, unplayed unit passes every deliverable.
step 4: seal with readback at remote head is right in words, but no command compares the remote copy, and steps sum 1+2+3+1=7 min against estimated_minutes 6 (bucket 10, kill 20).

deliverable 1: children --all-done on audio_line_status — planted-fail: C1 BEAT-TEXT-FILL CANCELLED + C2 JSON-CHECK DONE, no BEAT-AUDIO-LINK or UNIT-AUDIO-FEEL child at all, printed CHILDREN DONE 2/2 exit 0; the same set with --expect-types BEAT-TEXT-FILL,BEAT-AUDIO-LINK,UNIT-AUDIO-FEEL,JSON-CHECK exits 1 naming the three missing, but the type does not use it. The check also never reads /unit/audio_line_status, whose required value is defined nowhere.
deliverable 2: check_all --config on the unit file — planted-fail: check_all proves whole-video compartment consistency, not that this unit is staged or playable; a consistent but unstaged unit with silent beats passes, and <video_config> is not in instance_fill resolve as a named token the mint can verify.
deliverable 3: hq submit note test -f — planted-fail: empty note file passes test -f exit 0 (run); note path is also absent from target_files=[unit-NN.json], so the commit checker would refuse or ignore the note the type requires.

deliverable 4: there is no fourth deliverable — review_check counts 4 because "check_all.py" contains "check" and the unquoted front-matter keys make its json parse fail; that parser fragility aside, the missing staging/playable proof above is the real fourth deliverable this type needs — planted-fail: unstaged unit passes deliverables 1-3 exit 0.

standards: audio A1 (one take per beat, audio is the only stored time) and structure S1 are injected, but no check reads takes, onsets or playability, so A1 is carried by the children only if they actually ran — which deliverable 1 does not prove.
deps: BEAT-TEXT-FILL, BEAT-AUDIO-LINK, UNIT-AUDIO-FEEL and JSON-CHECK are the children; ready_when "unit beats created and transcript locked" names no producing instances (BEAT-CREATE / transcript lock) at sha, and depends_on_instances=<all children> is unfilled at mint.
verdict: change
change: deliverable 1 use children --all-done --expect-types BEAT-TEXT-FILL,BEAT-AUDIO-LINK,UNIT-AUDIO-FEEL,JSON-CHECK and define+check the audio_line_status value
change: add a staging deliverable with a real command proving the staging head carries this unit sha and the player loads it, or drop the staged/playable promise from output and section 4
change: note check test -s with non-whitespace content and add the note to target_files
change: fix do_not_pick_when vs child creation, name who mints the children, ready_when names producing instances DONE at sha, estimate 7 or steps re-timed
