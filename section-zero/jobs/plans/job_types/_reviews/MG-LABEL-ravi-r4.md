# MG-LABEL deep review r4 — Ravi, 2026-12-15
type: MG-LABEL v4 (Noema) · method: whole type + r3 read; deliverable checks run verbatim on planted still/note in ~/workspace/scratch/tldr1321-main/

## r3 change lines vs v4
DONE: ready_when pins ASSET-PLAN row with anchor ids/stage, locked transcript at sha, anchor elements DONE, label standards; subgroup motion, standards [visual, transcript, structure]; label_file deliverable 1 is a labels-mode check with transcript/anchors/font/px/contrast/states/max tokens; proof_still + phone-legibility review_method; ASSET-REGISTER handoff. The labels mode itself does not exist yet.

step 1: Claim via jobs.py at fresh head, resolve placeholders from plan row/standards, target_files includes label_file/proof_still/note — mint boundary named.
step 2: Labels only from locked narration words, anchor ids from plan row, count within stage max, render phone-width proof over scene still — render method and scene-still source unnamed.
step 3: Run checks, hand to ASSET-REGISTER, seal, readback remote head, hq note exact lines — prepared is not landed, stated.

deliverable 1: labels asset_checks labels --transcript/--transcript-sha/--anchors/--font/--min-px/--min-contrast/--states/--max — planted-fail: labels mode does not exist, command exits 2 usage on any label file; HELD held_on labels-check is honest, but the type nowhere specifies label_file schema (keys per label) for REV-GATE-BUILD to build against, so the checker job must invent the record it checks.
deliverable 2: proof_still still-ext+dims+content — planted-fail: 800x600 random noise passes all three exit 0 (run earlier this sprint); still is not tied to label_file or scene still, phone legibility is reviewer-sample only.
deliverable 3: hq_note asset_checks note --require result — result: x refused exit 3 in sibling run; planted-fail: none in note gate.

standards: visual V5 lettering legibility and V1 stage label cap govern size/count, transcript T1 locked words only, structure S1 scene compartment; label_font/label_min_px/label_min_contrast/label_states are keyed standards named with HELD, good.
deps: ASSET-PLAN row DONE produces labels/anchors/stage; locked transcript producer supplies transcript_file at sha; anchor element types (MG-ELEMENT/BL-MODEL) DONE; REV-GATE-BUILD produces labels mode; ASSET-REGISTER consumes.

## Four lenses
category: atomic builder asset/motion bucket 10; one scene label set fits.
video-agnostic: tokens generic, no video names; output line "label record text exact" is vague for a reusable type.
compartment: scene right for one scene's labels.
information flow: PDF->assets label right; narration words flow transcript->labels with no schema at the join.

verdict: change
change: define label_file schema in the type (per-label id, text, anchor_id, state set, size/contrast fields) so REV-GATE-BUILD builds labels mode to a spec and invented text plant has a defined refusal
change: proof_still tied to label_file + scene still (record with label_file sha and scene still sha, or labels mode renders/compares) — noise still plant must refuse
change: output field states the real deliverable (label_file schema + proof_still) instead of "label record text exact"; inputs list transcript/anchor producers, not only ASSET-PLAN
