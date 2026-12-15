# MG-RIG deep review r3 — Ravi, 2026-12-15
type: MG-RIG v3 (Noema) · method: whole type + r2 read, planted inputs run in /tmp/sz1251e, exit codes below; check_types 0 defects

## r2 vs v3
Landed: count=13 literal gone, keyed rig_arrow_count/rig_labels_early/rig_labels_later named with missing-key STOP, ready_when pins ASSET-PLAN motion row with panel cite and kind plus BL-MODEL/MG-LABEL when depended on, compartment unit, subgroup motion, standards_groups [visual, structure], ARC residue gone, rig_file/rig_arrow_count/rig_labels_max fills, note greps instance_id, one row+kind in step 2, no stored times, fan tips span 3 axes stated. Not landed: side_chats still [builder, reviewer]; step 3 has no ASSET-REGISTER hand-off (MG-ELEMENT/MG-LABEL got it, this did not); proof still mentioned in step 2 but is no deliverable; per-kind params unchecked; early/later label caps collapsed to one rig_labels_max with no stage; fan-not-coplanar stated, checked by nothing.

step 1: claim fresh-head first-commit-wins and resolve placeholders from plan row/standards is right, but target_files only required to include hq note, not rig_file or proof still, and no claim-deciding command is named.
step 2: build rig for one row+kind with counts/caps from keyed standards, no stored times, fan tips span 3 axes, proof still dims/content — right instruction set, but which cap (early vs later) applies is never resolved and proof still has no path, dims or content bound.
step 3: run checks, seal, readback, note — no hand-off to ASSET-REGISTER and no readback command, so the rig seals into nowhere named.

deliverable 1: rig jq kind/arrow_count/labels/no-times — planted-fail: coplanar fan {"kind":"fan","arrow_count":13,"labels":[],"tips":[[1,0,0],[0,1,0],[1,1,0]]} exit 0 (run) and nested stored times {"params":{"times":[1,2]}} exit 0 (run), good arrows rig exit 0, kind banana exit 1, arrow_count 12 vs standard 13 exit 1; kind/count/cap now refuse, but V2 coplanarity, per-kind params, nested times and proof still are unproven, and a fan/sphere is forced to carry arrow_count == rig_arrow_count even where arrows are not its parameter.
deliverable 2: hq_note grep instance_id — planted-fail: note "x" lacking the instance id exit 1 (run, same check shape), note naming the instance exit 0; correct refusal, hole is target_files membership only.

standards: V1 counts/caps now keyed and read at claim, V2 fan-not-coplanar real 3D stated but unchecked; structure S2 no-stored-times checked only at top level, S1 rig params as decision record. Stage (early/later) must resolve which label cap binds.
deps: ASSET-PLAN produces the row, BL-MODEL and MG-LABEL produce depended-on model/labels, ASSET-REGISTER must consume the rig and is unnamed in step 3.

## Four lenses
category: atomic builder, motion, unit, 9/10/20 sizing coherent — best of this batch; side_chats reviewer residue only.
video-agnostic: clean — no count literal, no ARC, values keyed; stage resolution is the remaining invention point.
compartment: unit correct (rig reused across scenes); proof still has no compartment home or target_files place.
information flow: PDF->assets in, but out-flow stops at seal — no register hand-off, proof still never flows to a check.

verdict: change
change: 1. rig checker verifies per-kind params, fan tips span 3 axes (coplanar planted exit 0 must refuse), no times at any depth (nested planted exit 0 must refuse), arrow_count required only for kinds that have arrows; proof still becomes a deliverable with dims/content check
change: 2. resolve rig_labels_max from stage (early vs later standard) in instance_fill with the stage named; step 3 hands to ASSET-REGISTER, step 1 target_files includes rig_file, proof still and note
change: 3. side_chats [builder]; name readback command
