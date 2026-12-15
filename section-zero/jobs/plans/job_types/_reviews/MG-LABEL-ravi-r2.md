# MG-LABEL deep review r2 — Ravi, 2026-12-15
type: MG-LABEL v2 (Noema, version: 2 verified in file) · method: whole type + r1 + fix-pack n-1753 read, planted inputs run in /tmp/sz1228r2, exit codes below

## r1 / fix-pack n-1753 vs v2
Almost nothing landed. n-1753 specified: ready_when one ASSET-PLAN row listing labels with anchor ids and V1 stage, locked transcript at sha, anchor elements DONE, label standards present; compartment scene; subgroup motion; side_chats [builder]; standards_groups [visual, transcript, structure]; Context/filter_tags without ARC; resolved label_file/transcript/label_min_px/label_states/max_labels; target_files [label_file, hq note]; note checked by instance_id; step 3 hand-off to ASSET-REGISTER; labels checker as a plan job; phone-legibility proof. v2 has only compartment scene from that list: ready_when is still bare "depends_on ASSET-PLAN instance DONE at sha", subgroup readiness, side_chats [builder, reviewer], standards_groups [visual], Context still "Hadi ARC/walkthrough", filter_tags still transcript-or-pdf-ready, instance_fill only record_file/lead_inbox, no label_file, no transcript, no states, no hand-off, no legibility proof. Generic shell changes only: provenance-length jq and whitespace-refusing note grep. Output still promises "label record text exact" and no check reads any label text.

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work is unchanged, names no deciding command, and pins no plan row, transcript sha or anchor element, so which labels, anchored where, in which V1 stage, is unknown at claim.
step 2: label set dyslexic-friendly with states parameters in about 3 minutes names no font, size floor, contrast, state list or label-count bound, and no source for the exact text, so invented wording at any size satisfies the step as written.
step 3: seal final commit, remote readback, one-line inbox note is unchanged; readback has no proving command, the note is not required in target_files, and there is no hand-off to ASSET-REGISTER or phone-legibility proof before sealing.

deliverable 1: record jq -e '(.provenance|length>0)' — planted-fail: {"provenance":123} exit 0 and {"provenance":["a"]} exit 0, good {"provenance":"x"} exit 0, empty exit 1, missing exit 1, non-JSON exit 5, all run; no deliverable opens a label file, so 9px invented text, duplicate ids, a missing highlight state and four labels over a max of three (n-1753's planted set) all pass untouched because nothing reads them.
deliverable 2: hq_note grep non-space — planted-fail: one-character note "x" exit 0, whitespace-only exit 1, empty exit 1, real note exit 0, run; note need not name the instance and is not required in target_files.

standards: V1 governs label count by stage and V3 makes each label id the name a pulse binds to, V8 is the frame a pixel floor is measured against and V6 sets the ground for contrast, yet standards_groups is [visual] only and no id is read; transcript group missing although T1/T2 require label text to be locked narration wording; structure missing although S1/S2 keep text, size and states in the record and timing as later anchors; label_font, label_min_px, label_min_contrast and label_states from n-1753 are absent.
deps: ASSET-PLAN is named but unpinned (no row, anchor ids or V1 stage required); the locked transcript and the anchor producers MG-ELEMENT and BL-MODEL are not named as inputs at all; downstream ASSET-REGISTER, MG-EFFECT and BEAT-VISUAL-ADD consume label ids and text this type never proves.

## Four lenses
category: atomic builder and 5 min / bucket 5 / kill 10 fit, but subgroup "readiness" mislabels a motion typography job and the single work step is unbounded in label count.
video-agnostic: section 2 still names "Hadi ARC/walkthrough" and dyslexic-friendly is asserted with no font/size standard behind it, so the look is per-worker taste inside a reusable type.
compartment: scene is now correct, but the label set itself has no file or compartment home in the deliverables, only a provenance record, so states and anchors live nowhere checkable.
information flow: PDF->assets is the label, yet the transcript that must supply the exact words never flows in and label text never flows out; "text exact" is a promise with no input and no check.

verdict: change
change: 1. land n-1753 as written: ready_when pins the ASSET-PLAN row (labels, anchor ids, V1 stage), locked transcript at sha, anchor elements DONE and label standards; subgroup motion, side_chats [builder], standards_groups [visual, transcript, structure], drop ARC/transcript-or-pdf-ready
change: 2. make the label file deliverable 1 with a real labels check (unique ids, required keys, every word in the narration, size floor, all states, count against V1 stage) built as a plan job first and HELD until it exists; a provenance-length jq accepting {"provenance":123} proves nothing about labels
change: 3. instance_fill resolves label_file, transcript, label_min_px, label_states and max_labels, target_files includes label file and hq note, note check greps instance_id, add the phone-width legibility proof, step 3 hands to ASSET-REGISTER
