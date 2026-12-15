# MG-RIG deep review r4 — Ravi, 2026-12-15
type: MG-RIG v4 (Noema) · method: whole type + r3 read; deliverable checks run verbatim on planted rigs in ~/workspace/scratch/tldr1321-main/

## r3 change lines vs v4
DONE: rig mode deliverable with arrow-count/labels-max/stage tokens, interim jq refuses nested times (plant exit 1) and labels-as-string (exit 1), proof_still deliverable, rig_labels_max resolved by stage, ASSET-REGISTER handoff, readback named. Rig mode still missing; interim jq still seals coplanar fan if HELD is bypassed at mint.

step 1: Claim via jobs.py, resolve placeholders, target_files rig_file/proof_still/note, rig_labels_max from early/later by stage — stage resolution mechanical.
step 2: Build rig one row+kind, counts from keyed standards never hard-coded, no stored times, fan tips span 3 axes, render proof still — rig_file schema (tips/params per kind) nowhere defined.
step 3: Run checks, interim jq additional only never seal proof, hand to ASSET-REGISTER, seal, readback, note — HELD discipline stated in step.

deliverable 1: rig asset_checks rig --arrow-count/--labels-max/--stage — planted-fail: rig mode does not exist, exits 2 usage on any rig file; HELD held_on rig-check honest, schema for the mode undefined in type.
deliverable 2: rig_interim jq kind/arrow_count/labels/no-times — nested times exit 1, labels string exit 1, run; planted-fail: coplanar fan tips [[1,0,0],[0,1,0],[-1,0,0]] exits 0, and a rig with no tips/params at all also satisfies the jq, so interim proves kind label only.
deliverable 3: proof_still still-ext+dims+content — planted-fail: noise still passes exit 0, untied to rig_file.
deliverable 4: hq_note note --require result — result: x refused exit 3 sibling run; planted-fail: none in note gate.

standards: visual V1 stage label caps rig_labels_early/later and rig_arrow_count keyed with missing-key STOP, structure S1 unit compartment; no V-id cited in body beyond standard key names.
deps: ASSET-PLAN row DONE produces kind/panel cite/stage; BL-MODEL/MG-LABEL DONE when row depends; REV-GATE-BUILD produces rig mode; ASSET-REGISTER consumes rig + still.

## Four lenses
category: atomic builder asset/motion bucket 10; one rig per row fits.
video-agnostic: kind enum arrows/fan/sphere generic; arrow count from standards, not hard-coded — the 13-arrow rule correctly lives in standards.
compartment: unit stated while sibling MG types are scene; rig spanning a unit is plausible but the difference is unexplained.
information flow: PDF->assets right; geometry flows plan row -> rig_file with no schema at the join.

verdict: change
change: define rig_file schema per kind in the type (tips/params/labels fields) as the spec REV-GATE-BUILD builds rig mode against, including coplanarity and per-kind param refusals
change: interim jq refuses rigs missing kind-required fields (fan without tips, arrows without arrow_count) so a kind-label-only record cannot pass even interim
change: proof_still tied to rig_file sha in a record; compartment unit vs scene justified in Start or aligned with MG siblings
