---
type_id: PDF-PANEL-IMAGE
title: One generated panel image, composition kept
group: pdf
subgroup: production
version: 9
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
side_chats:
- builder
- reviewer
filter_tags:
- pdf
- forward
- transcript-or-pdf-ready
ready_when: 'ref_kind approved_panel: the approved unit PDF at a sha whose bytes hash-match that unit''s STAMPS.md, page+panel box named at mint; ref_kind draft_brief: depends_on PDF-SEG-DRAFT instance
  DONE at sha whose panels[] record for panel_id names brief_file and prompt_file. Both: injected visual standards carry V8 image_min_px, V9 image_provenance_keys, V10 image_min_std, V38 panel_comp_min,
  V39 overlay_halo_max, V40 panel_seam_max, V42 panel_inset_max and the unit''s style_category (missing any = STOP at mint)'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: held_on input missing, frozen span, maker would review own work, approved PDF bytes not hash-matching STAMPS
inputs:
- 'ref_kind approved_panel: approved unit PDF page crop (panel interior) at a STAMPS-matched sha = composition_ref and overlay_source'
- 'ref_kind draft_brief: PDF-SEG-DRAFT instance DONE at sha, its panels[] record for panel_id, brief_file + prompt_file'
- injected style_category pair anchors (WORKSHOP / COMPUTER SPACE approved panels) and the PDF-PANEL-IMAGE skill with its D42 good/bad examples
output: 'plate_file: ONE generated image per panel, no lettering, composition from composition_ref (camera, framing, objects, free text zones); image_file: approved_panel = plate + the reference''s in-panel
  overlays (balloons, readout cards, labels) composited from the approved pixels with no carried-over background; draft_brief = the plate itself (lettering stays PDF-SEG-IMAGE''s). Provenance record: V9
  keys + ref_kind, composition_ref, composition_ref_sha, prompt_sha, plate_sha, image_sha. PDF-layer gate (Hadi D41 2026-12-16 16:46): composition kept + text legible; no look score'
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: 'non-maker reruns the deliverable checks, then looks at plate and image beside composition_ref on two axes only (D41): COMPOSITION kept (camera, framing, every object, free text zones) and
  TEXT legible at phone size; forbidden traits from the skill (pasted-collage/flat lighting, shadow blobs or stray marks, cut-out halos, collage split) are a reject with the panel and the trait named; never
  a look score, never ''make it prettier'' (fine look is the asset layer''s, D41); sample 5 provenance claims, pass only if <=1/5 wrong'
film_or_system: film
skills_to_load:
- PDF-PANEL-IMAGE
standards_groups:
- transcript
- visual
instance_fill:
- objective
- source
- scope
- target_files
- target_paths
- ref_kind
- composition_ref
- composition_ref_sha
- overlay_mask_file
- plate_file
- image_file
- provenance_file
- draft_file
- prompt_file
- brief_file
- panel_id
- width
- height
- std_min
- comp_min
- halo_max
- seam_max
- inset_max
- style_category
- lead_inbox
info_flow: transcript->PDF
compartment: segment
ab_role: none
ab_existing: refuse
deliverables:
- kind: image
  path: plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-plate.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-plate.png --min-w 1920 --min-h 1080 && python3 plans/core/jobs/asset_checks.py content plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-plate.png
    --min-std 12 && python3 plans/core/jobs/asset_checks.py still-ext plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-plate.png && python3 plans/core/jobs/pdf_panel_checks.py single plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-plate.png
    --max-seam 0.45 --max-inset 0.75
- kind: composition
  path: plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-plate.png
  check: test approved_panel != approved_panel || python3 plans/core/jobs/pdf_panel_checks.py comp plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-plate.png plans/context/units/panel-refs/u5p7-P4-ref.png
    --min 0.5
- kind: overlay
  path: plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.png --min-w 1920 --min-h 1080 && ( test approved_panel = approved_panel && python3 plans/core/jobs/pdf_panel_checks.py
    halo plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.png plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-plate.png plans/context/units/panel-refs/u5p7-P4-ref.png --masks plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-mask.png
    --max 0.15 || test approved_panel = draft_brief -a "$(sha256sum < plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.png)" = "$(sha256sum < plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-plate.png)"
    )
- kind: provenance
  path: plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.provenance.txt
  check: python3 plans/core/jobs/asset_checks.py provenance plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.provenance.txt --require prompt,model,seed_or_id,plan_row,cite,ref_kind,composition_ref
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.provenance.txt composition_ref_sha plans/context/units/panel-refs/u5p7-P4-ref.png &&
    python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.provenance.txt plate_sha plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-plate.png
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.provenance.txt image_sha plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.png
    && ( test approved_panel = approved_panel || python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.provenance.txt prompt_sha plans/context/units/panel-refs/u5p7-P4-ref.png
    )
- kind: hq_note
  path: plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2.files/submit.md --instance PDF-PANEL-IMAGE-u5p7-P4-ravi-R2 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
drafted_by: Ravi (D41/D42 v-next draft, Noema's view owed)
reviewed_by: ''
instance_id: PDF-PANEL-IMAGE-u5p7-P4-ravi-R2
type_version: 9
lifecycle: IN_REVIEW
held_on: ''
objective: 'PANEL-IMAGE v9 test round R2 (ravi side, same input both sides): remake approved panel P4 of Unit 5 approved v5 panels P3 (page 6 top) and P4 (page 7 bottom); pages 6/7 are not 2x2 and their
  TARGET diagrams are multi-frame by design, excluded (D42 anchor 2). ref_kind approved_panel, style_category COMPUTER SPACE (V41 map in fill). One generated plate image, composition from composition_ref,
  balloons/cards/labels overlaid from approved pixels, no look score (D41). composition_ref_sha in this fill is the git blob pin; in the provenance record composition_ref_sha/plate_sha/image_sha must be
  full sha256sum (64-hex) per record-sha-full. draft_file/prompt_file/brief_file are unused for approved_panel and point at composition_ref.'
source:
- path: plans/context/units/unit-05-APPROVED-v7.pdf
  sha: ca143188f46419e9f2af2e5b1360f0f61c333402
- path: plans/context/STANDARDS.draft.json
  sha: adc2efa65dbe670ad9ad9750bf4a9a50335ef394
- path: plans/context/units/panel-refs/u5p6-P3-ref.png
  sha: 7cb3dde3ebd9af3692f78fb7c7313aa4541a622a
- path: plans/context/units/panel-refs/u5p7-P4-ref.png
  sha: cb012fe99392447d4801d153047a37c54f5fe187
scope:
  video: section-zero
  unit: unit-05
  segment: p6-p7
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2.md
- plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-plate.png
- plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.png
- plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-mask.png
- plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.provenance.txt
- plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-1852
claimed_at: '2026-12-16T23:53:15+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-16T23:56:30+00:00'
own_minutes: 3.2
attempts: 0
side: ravi
run_kind: test
priority: 2
lead_inbox: inbox_ravi
hadi_exception: 'D41/D42 (Hadi 2026-12-16 16:46/16:48): approved U1-U5 panels remade through PANEL-IMAGE test rounds, both anchors minted together two rounds ahead; ask A-3'
ref_kind: approved_panel
composition_ref: plans/context/units/panel-refs/u5p7-P4-ref.png
composition_ref_sha: cb012fe99392447d4801d153047a37c54f5fe187
composition_ref_sha256: 4114a2bed7a8d063f53d96b03c23ffcea3ab374521a0b433d5f7e3ffd3db7b62
overlay_mask_file: plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-mask.png
plate_file: plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4-plate.png
image_file: plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.png
provenance_file: plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.provenance.txt
draft_file: plans/context/units/panel-refs/u5p7-P4-ref.png
prompt_file: plans/context/units/panel-refs/u5p7-P4-ref.png
brief_file: plans/context/units/panel-refs/u5p7-P4-ref.png
panel_id: P4
width: 1920
height: 1080
std_min: 12
comp_min: 0.5
halo_max: 0.15
seam_max: 0.45
inset_max: 0.75
style_category:
  unit-01: WORKSHOP
  unit-02: WORKSHOP
  unit-03: WORKSHOP
  unit-04: WORKSHOP
  unit-05: COMPUTER SPACE
  unit-06: COMPUTER SPACE
  unit-07: COMPUTER SPACE
  unit-08: COMPUTER SPACE
  unit-09: COMPUTER SPACE
  unit-10: COMPUTER SPACE
  unit-11: COMPUTER SPACE
  unit-12: COMPUTER SPACE
  unit-13: COMPUTER SPACE
  unit-14: WORKSHOP
input_sha: 614dcd803f4999ce387d7b845b72798564f39b87
history:
- 2026-12-16T23:37:56+00:00 PLANNED->PENDING minted
- 2026-12-16T23:39:35+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T23:53:15+00:00 CLAIMABLE->CLAIMED by TestB-1852
- 2026-12-16T23:56:30+00:00 CLAIMED->RUNNING
- 2026-12-16T23:56:30+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.png
- 2026-12-17T01:01:44+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent (C110, MAIN-1950r)
- '2026-12-17T03:19:58+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> fallback-lane: review deadline 30m exceeded: submitted 2026-12-16T23:56:30+00:00, age 203m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
kill_at: '2026-12-17T00:13:15+00:00'
skill_path: plans/job_types/_skills/PDF-PANEL-IMAGE.skill.md
skill_sha: 47434c0c59c689508494bd523cf3cb65ea9ca699fda64c1c6dd537f29755b777
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
seal_output: plans/job_instances/PDF-PANEL-IMAGE-u5p7-P4-ravi-R2/P4.png
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: 'backfill from hq/lane_tldr/TestB/20261216-1852-resp.md (decision: accept, written after seal): RESPOND v12 gave test runs no stamp (MAIN-1950r)'
  at: '2026-12-17T00:56:43+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-17T00:56:43+00:00'
reassigned_from: noema-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-16T23:56:30+00:00, age 203m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-17T03:19:58+00:00'
---

# PDF-PANEL-IMAGE — One generated panel image, composition kept

## 1. Start
Make ONE generated image for one panel whose composition comes from a reference, then put the words back on top. Hadi D40 (2026-12-16 16:24): each PDF panel is one generated image, aesthetically clean, with text, notes, labels and readouts overlaid in the approved composition style, never a collage of screenshots. Hadi D41 (16:46): the PDF is a starting point; the gate at this layer is composition kept and text legible, no look polish; fine look and per-object consistency are made later at the asset layer (e.g. the tray made once and tweaked to the PDF's light). Hadi D42 (16:48): the stamped U4 p2 pilot is the skill's good example so every PDF the graduated chain makes inherits the look. Two reference kinds: approved_panel (remake of an approved U1-U5 panel; composition and overlays from that panel) and draft_brief (a new unit; composition from the PDF-SEG-DRAFT brief, style from the unit's style_category anchors). A/B role: none; a rerun on the same panel refuses (plate exists).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. instance front matter, ref_kind and the composition_ref at its minted sha (approved_panel: the crop of the panel interior from the STAMPS-matched approved PDF; draft_brief: the brief_file + prompt_file named by the draft's panels[] record)
2. the injected PDF-PANEL-IMAGE skill: D42 good example (stamped pilot) and bad example (flat pasted-collage lighting), forbidden traits
3. the unit's style_category from video.json standards and its approved anchor pair (WORKSHOP U1-U4 / COMPUTER SPACE U5) - style reference only, never a composition to copy
4. injected visual standards V8 V9 V10 V38 V39 V40

## 3. Steps (stamp each step's start time in the job file)
1. Verify claim (1 min): lane_wake already claimed this instance (the picker is the only claimer); confirm `claimed_by`/`claimed_at` are yours at fresh head, else stop.
2. Generate the plate (3 min): approved_panel: image-to-image from composition_ref with every object, camera and free text zone restated, lettering removed and those zones kept calm, one shared light with real contact shadows, nothing pasted on, nothing added/moved; draft_brief: from the prompt file verbatim plus the style_category anchor as style reference. No text in the plate. Look at it: one scene (no split/inset), no stray blobs or marks; one retry with a negative line for a named artifact, then BLOCKED naming it (never a third look iteration, D41).
3. Overlay (1 min, approved_panel only): composite the reference's balloons and readout cards from the approved pixels (component mask, hole-filled, feathered), labels as ink strokes only; save the union mask as overlay_mask_file. If halo refuses because a label carries old background, re-letter that label in the approved hand-lettered style instead of cutting it. Page header and P-line captions are not this job's (they stay on the page). draft_brief: image_file is the plate byte-for-byte; lettering is PDF-SEG-IMAGE's.
4. Write the provenance record (1 min) (key: value lines): V9 keys + ref_kind, composition_ref, composition_ref_sha, plate_sha, image_sha (+ prompt_sha for draft_brief); run every deliverable check until exit 0.
5. Seal (1 min): final commit with the stamp → readback at remote head → submit record in plans/job_instances/<instance_id>.files/submit.md (the side-chat agent posts the pointer; never a lead inbox).

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files (plate, image, mask, provenance, job file, submit note); no JSON compartment is written.
- Deliverable checks pass; planted: composition lost (CAL U4S1 generated panel vs approved: edge-ssim 0.04-0.15 < V38 0.50), wrong panel's reference (P1 plate vs P2 ref 0.09), half-and-half collage (seam 0.52 > V40 0.45), inset/quadrant collage (inset corner 0.926 > V42 0.75; seam alone 0.397 passes, composition alone 0.490 vs 0.50 is inside noise - Noema n-2251), cut-out labels/balloons carrying old background (halo 0.46-0.51 > V39 0.15), draft_brief image differing from its plate, missing ref_kind/composition_ref provenance key, composition_ref_sha not matching the reference, unfilled comp_min/halo_max/seam_max/inset_max (checker refuses), undersized/flat/wrong-extension plate, empty note - each refuses; the stamped D40 pilot panels pass (edge-ssim 0.54-0.62, halo 0.034-0.081, seam 0.23-0.40, inset corner 0.465-0.625 < V42 0.75).

## 5. Report + git stamp
Subject: `<instance_id> panel image (one generated image, composition kept)`
Trailers: `Job-Type: PDF-PANEL-IMAGE@v9` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Inset collage: caught directly by the inset-corner check (interior corner where a vertical and a horizontal straight strong-step segment, each >=30% of the panel dimension, meet; plant 0.926 and synthetic centre inset 0.958 vs V42 0.75, stamped pilot 0.465-0.625). Remaining gap: a small, low-contrast or feathered-edge inset can score under V42 (synthetic small inset 0.65, quadrant 0.70) and a full-width strip has no interior corner (0.50) - those stay reviewer-and-composition judged; shadow blobs/stray marks are reviewer-and-skill only (no deterministic check).
- Thin margin: lowest stamped-pilot panel 0.536 vs V38 0.50 and P3-vs-P4 (same camera) 0.468; widen the sample on the first two test rounds before graduation and re-derive V38 from them.
