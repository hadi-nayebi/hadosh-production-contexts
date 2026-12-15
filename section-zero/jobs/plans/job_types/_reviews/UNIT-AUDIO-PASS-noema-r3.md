# UNIT-AUDIO-PASS v4 deep review r3 — Noema, 2026-12-15 wake1423
type: UNIT-AUDIO-PASS v4
method: whole type file read fresh at head 0da7c851 under claim lock UNIT-AUDIO-PASS.review.v4.lock (f684413b). Deliverable 1 is inline bash/jq/grep in the type itself, planted for real against synthetic child instance files below; instance_checks.py not executed (no repo clone on this VM, prior-wake scripts failed an execution-risk check this wake). Steps sum 1+2+0+3+1=7 = estimated_minutes 7, bucket 10, kill 20.
r2 fixes verified: close recomputes beat ids from unit_file beats[] instead of resolve beat_count, one-open is deliverable 5 re-run at close, note binds audio_line_status=done. Both r2 change lines addressed in form; the recomputation has two holes.
step 1: claim + one-open in ready_when right.
step 2: mint one text/link child per beat id from pinned beats[], feel + check, dependency order right; but resolve={video_config, unit_file, lead_inbox} carries no sha, so "pinned" is prose — nothing in instance_fill pins the unit file version the beat ids were read from.
step 3: HELD on children, held time off kill clock, right.
step 4: close shape right, but the close bash greps parent_instance/type_id/lifecycle anywhere in each child file, not front matter only, and reads beat ids from the working unit_file at close, not the pinned sha.
step 5: seal readback + note right; target_files omits the parent job instance file plans/job_instances/<instance_id>.md (it is deliverable 1/5 path) while Done-check says commit touches exactly target_files.
deliverable 1: planted-fail exit 0: four children with front-matter lifecycle PLANNED and a quoted body line "lifecycle: DONE" pass the close bash for beats b1,b2 — grep proves a line exists somewhere, not the child's state. Planted-fail exit 0: beat b2 removed from unit_file before close, only b1 children present, close bash passes — coverage is recomputed from whatever beats[] says at close, so shrinking the unit shrinks the obligation; no sha pin stops it. Ghost-beat and short-count against the current file do refuse by construction (sorted equality).
deliverable 2: json_checks eq audio_line_status done — value only, guarded by deliverable 1 in intent.
deliverable 3: check_all --config <video_config> — config unbound to this unit/video in resolve; a green check on another config passes this deliverable.
deliverable 4: note binds instance + audio_line_status=done, result 3 words; substance beyond that is reviewer play-through in review_method, named.
deliverable 5: one-open re-run at close fixes r2 second change.
standards: audio + structure injected whole; A1 one take per beat carried by children only if close proves one finished child per real beat — deliverable 1 plants show it does not yet; compartment unit matches parent status write, beat paths owned by children.
deps: BEAT-CREATE beat containers, transcript lock, children BEAT-TEXT-FILL/BEAT-AUDIO-LINK/UNIT-AUDIO-FEEL/JSON-CHECK, OPS-INSTANCE-CREATE gap children, LIVE-PROMOTE consumes.
verdict: change
change: close reads child state from front matter only (parse the --- block; body-quoted lifecycle/type/parent lines refuse), planted PLANNED-with-quoted-DONE must exit 1
change: resolve pins sha and close recomputes beat ids from the unit file at that sha (git show <sha>:<unit_file>), planted beat-removed-at-close must exit 1; target_files adds plans/job_instances/<instance_id>.md and video_config bound to scope.video
