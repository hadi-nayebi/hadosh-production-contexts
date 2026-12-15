# MG-LABEL deep review r3 — Ravi, 2026-12-15
type: MG-LABEL v3 (Noema) · method: whole type + r2 read, planted inputs run in /tmp/sz1251e, exit codes below; check_types 0 defects

## r2 vs v3
Landed: ready_when pins ASSET-PLAN row (labels, anchor ids, stage), locked transcript at sha, anchor elements DONE, label standards named, labels checker HELD plan job; subgroup motion; standards_groups [visual, transcript, structure]; ARC residue gone; label_file/transcript_sha/label_min_px/max_labels in instance_fill; note greps instance_id; step 3 hands to ASSET-REGISTER; phone-width proof and non-maker legibility >=8 in step 2/section 4. Not landed: side_chats still [builder, reviewer]; label_states/font/contrast named in ready_when but no fill or check reads them; output still promises "label record text exact" and no check reads label text, anchor ids or narration wording. Sizing contradicts itself: estimated 5 / bucket 5 / kill 10 vs steps 1+8+1=10.

step 1: claim fresh-head first-commit-wins and resolve placeholders is right, but target_files only required to include hq note, not label_file, and no command decides a claim race.
step 2: labels only from locked narration words with anchor ids, count, size/contrast/states and phone-width proof over scene still — correct instruction, but contrast/font/states values reach no check and 8 minutes busts the 5-minute bucket.
step 3: run checks, hand to ASSET-REGISTER, seal, readback, note — hand-off landed; readback command still unnamed and legibility verdict has no deliverable home.

deliverable 1: labels jq count/unique-ids/size/states/transcript_sha — planted-fail: label with invented text "invented words", no anchor id, one arbitrary state "on" exit 0 (run), duplicate ids exit 1, size 9 under floor 14 exit 1, empty states exit 1; so count/size/unique now refuse, but text-exact vs narration, anchor existence, required state set, font and contrast are unproven and size_px is self-reported, not measured from any render.
deliverable 2: hq_note grep instance_id — planted-fail: note "x" lacking the instance id exit 1 (run in MG-ELEMENT set, same check shape), note naming the instance exit 0; correct refusal, hole is target_files membership only.

standards: V1 label count by stage reaches max_labels, V3 label ids, V8 pixel floor frame, V6 contrast ground; transcript T1 T2 require locked narration wording yet no word is compared; structure S1 S2 keep text/size/states in record with timing as later anchors. label_font/label_min_contrast/label_states must reach fills and the checker, missing standard = STOP.
deps: ASSET-PLAN produces the row, MG-ELEMENT and BL-MODEL produce anchors, ASSET-REGISTER, MG-EFFECT and BEAT-VISUAL-ADD consume label ids/text this type proves only in part.

## Four lenses
category: atomic builder, motion subgroup right; sizing incoherent and side_chats carries reviewer.
video-agnostic: clean of ARC; font/contrast as named standards is right, but unfilled they remain per-worker taste.
compartment: scene correct and label_file now exists as deliverable 1; proof still and legibility verdict float outside target_files.
information flow: PDF->assets, transcript now flows in by sha; flow breaks at text — narration words in, invented words out, check cannot tell.

verdict: change
change: 1. labels checker (HELD plan job, named builder) verifies every label word against locked narration at transcript_sha, anchor ids exist and match plan row, full required state set, font and contrast from standards; until built the type stays HELD, jq alone must not seal invented text (planted exit 0)
change: 2. instance_fill adds label_font, label_min_contrast, label_states; step 1 requires target_files include label_file, proof still and hq note
change: 3. fix sizing to one story (est/bucket/kill vs 10 planned step minutes), side_chats [builder], name readback command
