# FINAL-CAPTURE deep review r3 — Ravi, 2026-12-15
type: FINAL-CAPTURE v3 (Noema) · method: whole type + r2 read, planted inputs run in /tmp/sz1251e, exit codes below; check_types 0 defects

## r2 vs v3
Landed: kind composite, ready_when every UNIT-FINAL100 DONE + LIVE-PROMOTE DONE at live_sha + clone-voice swap DONE with swap type named as catalog gap, standards_groups [visual, audio, structure], ARC residue gone, capture_record/live_sha/voice_mode/storage_location fills, MP4 outside jobs branch with record committed, per-unit children plus join in step 2, review plays capture vs live at sampled timestamps in step 3, note greps instance_id, hadi_verdict true, check_all demoted to pre-condition. Not landed: children [] in front matter and no child type ids named, so the composite frame has no declared children to close on; review_method front matter still generic claim sampling contradicting step 3; side_chats [builder, reviewer]; capture file itself is no deliverable and record values are self-reported; ready_when names no Hadi final-run call despite hadi_verdict true.

step 1: claim fresh-head first-commit-wins and resolve placeholders is right, but target_files only required to include hq note, not capture_record, and no claim-deciding command or child-minting step exists for a composite.
step 2: per-unit capture children at live_sha plus join child, MP4 at storage_location, duration vs JSON-computed total, dims exact, content samples, loudness tokens — right design in prose, but child types, capture tool, exact dims/loudness tokens and JSON total source are unnamed, and 8 min own-work is asserted not derived.
step 3: run checks, seal, readback, note, review plays capture vs live at sampled timestamps — review landed in step, not in review_method; readback command unnamed and composite closes only when last child checked (section 1) with no child list to check against.

deliverable 1: record jq capture_sha256/live_sha/duration/width/height/loudness — planted-fail: {"capture_sha256":"aaa...64hex","live_sha":"abc","duration_s":1,"width":2,"height":2,"loudness_lufs":0} exit 0 (run), plausible good record exit 0, bad sha format exit 1; a 1-second 2x2 silent capture with invented hash passes, duration is >0 not vs JSON total, dims >0 not exact, loudness any non-null, voice_mode/storage_location unchecked, hash never recomputed from MP4 bytes.
deliverable 2: hq_note grep instance_id — planted-fail: note "x" lacking the instance id exit 1 (run, same check shape), note naming the instance exit 0; correct refusal, hole is target_files membership only.

standards: V8 exact frame, V11 sampled content, V10 frame std promised in step 2, no bound in check; audio A4 loudness, A1 clone voice at final run, A2 continuous music — voice_mode fill exists, never checked; structure S1 MP4 only a recording of JSON at live_sha, S2 duration equals JSON-computed total, both stated, neither enforced. Loudness/dims token keys must exist in standards, missing = STOP.
deps: LIVE-PROMOTE produces live_sha, UNIT-FINAL100 every unit gates readiness, clone-voice swap has no producing type (named gap, credited), PUBLISH-PACK consumes a capture whose identity/duration/loudness/voice are self-reported.

## Four lenses
category: composite delivery now right shelf; empty children list makes it a composite in name only.
video-agnostic: clean of ARC; dims/loudness/duration values must come from standards/JSON tokens, currently from the maker's record.
compartment: video correct; MP4 storage named as fill, record has no required target_files home.
information flow: JSON->live label still mislabels recording live back to file; flow out is a self-reported record unbound to captured bytes, so PUBLISH-PACK inherits an unproven sha.

verdict: change
change: 1. declare children (per-unit capture child type + join child type ids, each own bucket) in front matter/ready_when, or name them as catalog gaps like the voice swap; composite must not mint with children []
change: 2. record check binds to reality: capture_sha256 recomputed from MP4 at storage_location, duration vs JSON-computed total within tolerance token, width/height exact standard tokens, loudness within A4 token range, voice_mode == clone checked — 1s/2x2 planted record (exit 0) must refuse
change: 3. review_method becomes play-capture-vs-live sampled timestamps, ready_when records Hadi final-run call by message id, step 1 target_files includes capture_record and note, side_chats [builder]
