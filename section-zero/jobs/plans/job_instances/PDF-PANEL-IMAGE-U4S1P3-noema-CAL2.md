---
type_id: PDF-PANEL-IMAGE
title: One generated panel image, composition kept
group: pdf
subgroup: production
version: 11
status: draft-for-review
graduated_version: 9
graduated_at: '2026-12-17T01:20:55+00:00'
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
ready_when: 'counted_overlays (v11, A-209; r10 owner fix): mint fills counted_overlays=[{element,count_key}] with EXACTLY ONE entry, draft_brief only (approved_panel always []), when the brief/prompt names
  an element whose count is a standards key (today arrow -> rig_arrow_count, V25), else []; the entry count_key must equal the count_key fill; non-empty requires injected standards carrying that count_key,
  standards_file plus standards_sha (sha256 of its bytes) pinned at mint, plans/core/pdf/arrow_overlay.py present, prompt_strike clauses that are exact substrings of prompt_file, and overlay_spec_file/overlay_record_file
  paths minted; empty = v9 behaviour unchanged. ref_kind approved_panel: the approved unit PDF at a sha whose bytes hash-match that unit''s STAMPS.md, page+panel box named at mint; ref_kind draft_brief:
  depends_on PDF-SEG-DRAFT instance DONE at sha whose panels[] record for panel_id names brief_file and prompt_file. Both: injected visual standards carry V8 image_min_px, V9 image_provenance_keys, V10
  image_min_std, V38 panel_comp_min, V39 overlay_halo_max, V40 panel_seam_max, V42 panel_inset_max and the unit''s style_category (missing any = STOP at mint)'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: held_on input missing, frozen span, maker would review own work, approved PDF bytes not hash-matching STAMPS
inputs:
- 'ref_kind approved_panel: approved unit PDF page crop (panel interior) at a STAMPS-matched sha = composition_ref and overlay_source'
- 'ref_kind draft_brief: PDF-SEG-DRAFT instance DONE at sha, its panels[] record for panel_id, brief_file + prompt_file'
- injected style_category pair anchors (WORKSHOP / COMPUTER SPACE approved panels) and the PDF-PANEL-IMAGE skill with its D42 good/bad examples
output: 'plate_file: ONE generated image per panel, no lettering, composition from composition_ref (camera, framing, objects, free text zones); image_file: approved_panel = plate + the reference''s in-panel
  overlays (balloons, readout cards, labels) composited from the approved pixels with no carried-over background; draft_brief = the plate itself when counted_overlays is empty, else plate + the recorded
  counted overlay drawn by arrow_overlay.py (image_file never hand-edited; lettering stays PDF-SEG-IMAGE''s). Provenance record: V9 keys + ref_kind, composition_ref, composition_ref_sha, prompt_sha, plate_sha,
  image_sha. PDF-layer gate (Hadi D41 2026-12-16 16:46): composition kept + text legible; no look score'
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: 'non-maker reruns the deliverable checks, then looks at plate and image beside composition_ref on two axes only (D41): COMPOSITION kept (camera, framing, every object, free text zones) and
  TEXT legible at phone size; forbidden traits from the skill (pasted-collage/flat lighting, shadow blobs or stray marks, cut-out halos, collage split) are a reject with the panel and the trait named; never
  a look score, never ''make it prettier'' (fine look is the asset layer''s, D41); sample 5 provenance claims, pass only if <=1/5 wrong; counted element (v11) is never counted by eye: rerun arrow_overlay
  check, look only for stray counted elements left in the plate, origin marker vs arrow origin agreement, and overlay reading as part of the scene at phone size (D41, no look score)'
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
- counted_overlays
- count_key
- prompt_strike
- overlay_spec_file
- overlay_record_file
- standards_file
- standards_sha
info_flow: transcript->PDF
compartment: segment
ab_role: none
ab_existing: refuse
deliverables:
- kind: image
  path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png --min-w 1920 --min-h 1080 && python3 plans/core/jobs/asset_checks.py content plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png
    --min-std 12 && python3 plans/core/jobs/asset_checks.py still-ext plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png && python3 plans/core/jobs/pdf_panel_checks.py single plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png
    --max-seam 0.45 --max-inset 0.75
- kind: composition
  path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png
  check: test draft_brief != approved_panel || python3 plans/core/jobs/pdf_panel_checks.py comp plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png plans/context/units/panel-refs/u4p2-P3-ref.png
    --min 0.5
- kind: overlay
  path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.png --min-w 1920 --min-h 1080 && ( test draft_brief = approved_panel && python3 plans/core/jobs/pdf_panel_checks.py
    halo plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.png plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png plans/context/units/panel-refs/u4p2-P3-ref.png --masks plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-mask.png
    --max 0.15 || ( test draft_brief = draft_brief -a "[]" = "[]" -a "$(sha256sum < plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.png)" = "$(sha256sum < plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png)"
    ) || ( test draft_brief = draft_brief -a "[]" != "[]" && python3 plans/core/pdf/arrow_overlay.py check --record plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/overlay-record.json --image plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.png
    --plate plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png --standards plans/context/STANDARDS.draft.json --count-key rig_arrow_count ) )
- kind: provenance
  path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.provenance.txt
  check: python3 plans/core/jobs/asset_checks.py provenance plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.provenance.txt --require prompt,model,seed_or_id,plan_row,cite,ref_kind,composition_ref
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.provenance.txt composition_ref_sha plans/context/units/panel-refs/u4p2-P3-ref.png
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.provenance.txt plate_sha plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.provenance.txt image_sha plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.png
    && ( test draft_brief = approved_panel || python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.provenance.txt prompt_sha plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P3.prompt.txt
    ) && ( test "[]" = "[]" || python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.provenance.txt overlay_record_sha plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/overlay-record.json
    ) && python3 plans/core/jobs/asset_checks.py counted-bind plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2.md plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.provenance.txt --standards
    "plans/context/STANDARDS.draft.json" --overlay-record "plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/overlay-record.json"
- kind: hq_note
  path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2.files/submit.md --instance PDF-PANEL-IMAGE-U4S1P3-noema-CAL2 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
drafted_by: Noema v11 counted-bind owner fix (Ravi r10 problems 1-5; v10 counted-overlay render A-209; v9 D41/D42 draft by Ravi)
reviewed_by: ''
instance_id: PDF-PANEL-IMAGE-U4S1P3-noema-CAL2
type_version: 11
lifecycle: INVALIDATED
held_on: ''
objective: 'PANEL-IMAGE v11 CAL2 (supersedes v9 PENDING CAL, critique C9 pinned v9<current v11 + C46 unpinned sources; draft PDF-SEG-DRAFT-U4S1-noema-CAL DONE v18, sources sha-pinned) panel P3 unit-04 S1,
  ref_kind draft_brief from PDF-SEG-DRAFT-U4S1-noema-CAL (same chain kind as Ravi v8 CAL, paired evidence); compare to approved U4 page 2 panel P3; CALIBRATION (deviation C173, Hadi 2026-12-16 12:53 + 13:54;
  no star, no production): expected output is the same kind as approved Unit 4 page 2 (unit-04-APPROVED-v7.pdf sha256 f9f8d28dd1d7, panels P1-P4): fully raster comic panels, hand-lettered speech balloons
  drawn on the art (no typed captions under panels), warm illustrated workshop set continuous with Units 1-4, per-panel footer ''Pn · Bnnn · spoken … · frame …''. Scored against that page by a non-maker.
  v9 fills: composition_ref is the approved panel crop plans/context/units/panel-refs/u4p2-P3-ref.png (composition/overlay reference for scoring; draft_brief plate is generated from the draft brief+prompt,
  image_file = plate byte-for-byte, lettering stays PDF-SEG-IMAGE''s, overlay_mask_file unused for draft_brief); composition_ref_sha in this fill is the git blob pin, in the provenance record composition_ref_sha/plate_sha/image_sha/prompt_sha
  must be full sha256sum (64-hex) per record-sha-full. Numbers, each sourced in STANDARDS.draft.json: width/height 1920x1080 = V8 image_min_px, std_min 12 = V10 image_min_std, comp_min 0.5 = V38 panel_comp_min,
  halo_max 0.15 = V39 overlay_halo_max, seam_max 0.45 = V40 panel_seam_max, inset_max 0.75 = V42 panel_inset_max, style_category map = V41 (unit-04 WORKSHOP).'
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
  sha: cf87bef3d35bf25eadbae40b4c9403a20fd8869f
- path: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P3.txt
  sha: d5c7e294d2027867c2817af9a9b3af4d9927437e
- path: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P3.prompt.txt
  sha: 84ba93767f3f35fd8f64bf7b92efeaa93cfd8912
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
- path: plans/context/units/unit-04-APPROVED-v7.pdf
  sha: 706cbec7149886cda5eea1fecb4657dc37e8ca79
- path: plans/context/units/unit-04/desc_v7.json
  sha: 75b3bcaea632df45f8ab7e5d751d062bc989ebe4
- path: plans/context/units/panel-refs/u4p2-P3-ref.png
  sha: 293bf267bb7bff41e5b307646eed06c8b2b6b303
scope:
  video: section-zero
  unit: unit-04
  segment: S1
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2.md
- plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png
- plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.png
- plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-mask.png
- plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.provenance.txt
- plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2.files/submit.md
- plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/overlay-spec.json
- plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/overlay-record.json
target_paths: []
may_create_paths:
- plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/overlay-spec.json
- plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/overlay-record.json
depends_on_instances:
- PDF-SEG-DRAFT-U4S1-noema-CAL
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
maker_run: ''
held_since: ''
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
side: noema
priority: 30
run_kind: test
writer: Noema
lead_inbox: inbox_noema
calibration: C173
hadi_exception: 'C173 calibration exempt from mint freeze (parent task BACKLOG W9 2026-12-17; Hadi 2026-12-16 12:53+13:54): current-version CAL chain, no star, no production; supersedes stale-version CAL
  evidence (SEG-DRAFT ravi v16, PANEL v9 vs type v11, SEG-IMAGE ravi v11)'
ref_kind: draft_brief
composition_ref: plans/context/units/panel-refs/u4p2-P3-ref.png
composition_ref_sha: 293bf267bb7bff41e5b307646eed06c8b2b6b303
composition_ref_sha256: 63da20357a2614bdc469f143990b3d71e0135bfd3d129303398bf62062f5cdf6
overlay_mask_file: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-mask.png
plate_file: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3-plate.png
image_file: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.png
provenance_file: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/P3.provenance.txt
draft_file: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
prompt_file: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P3.prompt.txt
brief_file: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P3.txt
panel_id: P3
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
counted_overlays: []
count_key: rig_arrow_count
prompt_strike: []
overlay_spec_file: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/overlay-spec.json
overlay_record_file: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL2/overlay-record.json
standards_file: plans/context/STANDARDS.draft.json
standards_sha: cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
same_input_reason: C173 CAL2 current-version calibration rerun on approved U4 anchor; stale-version evidence cannot release hold
input_sha: 084b3feecf8bd9f1aa5cfda979f75e8b77ec4694
critique:
- pass: 1
  by: ravi-w9
  at: '2026-12-17T21:40:13+00:00'
  verdict: flagged
  note: 'W9 pass1 flagged C3-by-design: calibration chain inputs are side-specific (own SEG-CONTEXT/SEG-DRAFT CAL), anchor objective thresholds identical; current version, sources pinned where producer
    DONE, ravi panels HELD until ravi draft CAL2 DONE then repin'
  side: ravi
- pass: 2
  by: sprint1753-pass2
  at: '2026-12-17T22:59:03+00:00'
  verdict: flagged
  note: 'pass2 audit 17:55: C3 paired ravi copy pins different inputs / input_sha differs, so pair does not run same input; batch flaw across CAL2 panels, flag for delete+remint under same-input gate, do
    not approve'
  side: ravi
- pass: 3
  by: Production
  at: '2026-12-17T23:25:38+00:00'
  verdict: flagged
  note: audit PENDING p2 C3 pair pins different inputs input_sha 084b3fee vs 0e557c52; noema copy v11 current 7/7 pins match dep draft DONE, ravi copy HELD on PENDING PDF-SEG-DRAFT-U4S1-ravi-CAL2; same
    CAL2 pair-input design as open A-505, audit C3 has no calibration exception
  side: ravi
- pass: 4
  by: TestB
  at: '2026-12-18T02:20:59+00:00'
  verdict: flagged
  note: 'TestB 2119 pass4 flagged: audit C3 paired ravi-CAL2 pins different side-specific inputs, input_sha 084b3fee vs 0e557c52; partner HELD, its producer PDF-SEG-DRAFT-U4S1-ravi-CAL2 PENDING not DONE
    as objective claims, ravi draft/brief/prompt sources unpinned. This copy v11=current, sources sha-pinned, producer noema-CAL DONE v18, held_on empty PENDING, approved pdf sha256 f9f8d28d matches. Pair
    cannot give same-input evidence; already flagged pass1/pass2, escalate/delete-remint or accept calibration-by-design explicitly, do not keep offering passes.'
  side: ravi
- pass: 5
  by: Context
  at: '2026-12-18T02:38:42+00:00'
  verdict: flagged
  note: 'Context 2136 pass5 flagged: audit C3 paired ravi-CAL2 pins different inputs input_sha 084b3fee vs 0e557c52, partner HELD; both copies INVALIDATED 2026-12-18T02:37:42Z batch flaw delete TLDR-2130b during this wake, so same-input pair impossible as minted and pass5 offered on an invalidated round'
  side: ravi
minted_by: noema
history:
- 2026-12-17T21:37:54+00:00 PLANNED->PENDING minted
- '2026-12-18T02:37:42+00:00 PENDING->INVALIDATED batch flaw delete TLDR-2130b: open unclaimed, paired draft_brief inputs side-specific input_sha differ both sides, ravi HELD on own draft chain, same-input
  pair impossible (Context-2128 pass5); remint CAL3 approved_panel same input both sides'
---

# PDF-PANEL-IMAGE — One generated panel image, composition kept

## 1. Start
Make ONE generated image for one panel whose composition comes from a reference, then put the words back on top. Hadi D40 (2026-12-16 16:24): each PDF panel is one generated image, aesthetically clean, with text, notes, labels and readouts overlaid in the approved composition style, never a collage of screenshots. Hadi D41 (16:46): the PDF is a starting point; the gate at this layer is composition kept and text legible, no look polish; fine look and per-object consistency are made later at the asset layer (e.g. the tray made once and tweaked to the PDF's light). Hadi D42 (16:48): the stamped U4 p2 pilot is the skill's good example so every PDF the graduated chain makes inherits the look. Two reference kinds: approved_panel (remake of an approved U1-U5 panel; composition and overlays from that panel) and draft_brief (a new unit; composition from the PDF-SEG-DRAFT brief, style from the unit's style_category anchors). A/B role: none; a rerun on the same panel refuses (plate exists).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. instance front matter, ref_kind and the composition_ref at its minted sha (approved_panel: the crop of the panel interior from the STAMPS-matched approved PDF; draft_brief: the brief_file + prompt_file named by the draft's panels[] record)
2. the injected PDF-PANEL-IMAGE skill: D42 good example (stamped pilot) and bad example (flat pasted-collage lighting), forbidden traits
3. the unit's style_category from video.json standards and its approved anchor pair (WORKSHOP U1-U4 / COMPUTER SPACE U5) - style reference only, never a composition to copy
4. injected visual standards V8 V9 V10 V25 V38 V39 V40 V42 (V25 rig_arrow_count is the counted key; standards_file bytes must hash to the minted standards_sha or STOP)

## 3. Steps (stamp each step's start time in the job file)
1. Verify claim (1 min): lane_wake already claimed this instance (the picker is the only claimer); confirm `claimed_by`/`claimed_at` are yours at fresh head, else stop.
2. Generate the plate (3 min): approved_panel: image-to-image from composition_ref with every object, camera and free text zone restated, lettering removed and those zones kept calm, one shared light with real contact shadows, nothing pasted on, nothing added/moved; draft_brief: from the prompt file verbatim plus the style_category anchor as style reference; counted_overlays non-empty (v11, draft_brief only, exactly one entry): strike exactly the counted-element clause(s) named in prompt_strike (each an exact substring of prompt_file, auditable in provenance) and add one line asking for a single small origin marker where the element starts plus 'no <element>s anywhere' - a generator cannot place an exact count (U7S2P4 generated 16/17/15/20 vs standard 13, A-209), so the counted element is drawn, never generated. No text in the plate, and counted_overlays non-empty: zero counted elements in the plate (one retry naming the stray element, then BLOCKED). Look at it: one scene (no split/inset), no stray blobs or marks; one retry with a negative line for a named artifact, then BLOCKED naming it (never a third look iteration, D41).
3. Overlay (2 min, approved_panel composite or draft_brief counted overlay): composite the reference's balloons and readout cards from the approved pixels (component mask, hole-filled, feathered), labels as ink strokes only; save the union mask as overlay_mask_file. If halo refuses because a label carries old background, re-letter that label in the approved hand-lettered style instead of cutting it. Page header and P-line captions are not this job's (they stay on the page). draft_brief: counted_overlays empty = image_file is the plate byte-for-byte; non-empty = step 3b. Lettering is PDF-SEG-IMAGE's.
3b. Counted overlay (1 min, draft_brief with counted_overlays only): write overlay_spec_file {element, origin [x,y] at the plate's origin marker, pitch_deg matching the floor, length_px, optional directions/colours}; run `python3 plans/core/pdf/arrow_overlay.py draw --plate <plate_file> --spec <overlay_spec_file> --standards <standards_file> --count-key <count_key> --out <image_file> --record <overlay_record_file>`; count is read from the standards key, never from the spec; image_file = plate + recorded overlay, never hand-edit it (check re-renders byte-for-byte, a painted extra element refuses).
4. Write the provenance record (1 min) (key: value lines): V9 keys + ref_kind, composition_ref, composition_ref_sha, plate_sha, image_sha (+ prompt_sha for draft_brief; counted_overlays, count_key, prompt_strike and standards_sha mirror lines exactly as minted (counted-bind parses them from the instance + provenance files, apostrophes safe) plus overlay_record_sha when non-empty); run every deliverable check until exit 0.
5. Seal (1 min): final commit with the stamp → readback at remote head → submit record in plans/job_instances/<instance_id>.files/submit.md (the side-chat agent posts the pointer; never a lead inbox).

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files (plate, image, mask, provenance, job file, submit note); no JSON compartment is written.
- Deliverable checks pass; planted: composition lost (CAL U4S1 generated panel vs approved: edge-ssim 0.04-0.15 < V38 0.50), wrong panel's reference (P1 plate vs P2 ref 0.09), half-and-half collage (seam 0.52 > V40 0.45), inset/quadrant collage (inset corner 0.926 > V42 0.75; seam alone 0.397 passes, composition alone 0.490 vs 0.50 is inside noise - Noema n-2251), cut-out labels/balloons carrying old background (halo 0.46-0.51 > V39 0.15), draft_brief image differing from its plate (counted_overlays empty), counted overlay record 12 or 14 vs standard 13, spec directions != standard count, arrow from a second origin, two arrows within 5 deg, extra element painted on image after overlay (re-render sha), plate with generated counted elements plus overlay (stray count, reviewer reject), prompt_strike clause not a substring of prompt_file, empty strike, approved_panel with counted_overlays, a second counted entry, entry element/count_key mismatch, provenance mirror mismatch, or standards bytes drifted from the minted standards_sha / overlay record file_sha256 (counted-bind, asset_checks selftest PANEL r10 plants; arrow_overlay --selftest 10/10), missing ref_kind/composition_ref provenance key, composition_ref_sha not matching the reference, unfilled comp_min/halo_max/seam_max/inset_max (checker refuses), undersized/flat/wrong-extension plate, empty note - each refuses; the stamped D40 pilot panels pass (edge-ssim 0.54-0.62, halo 0.034-0.081, seam 0.23-0.40, inset corner 0.465-0.625 < V42 0.75).

## 5. Report + git stamp
Subject: `<instance_id> panel image (one generated image, composition kept)`
Trailers: `Job-Type: PDF-PANEL-IMAGE@v11` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Counted element: generated count is never trusted; overlay check refuses count != standards key, second origin, <5 deg separation, plate/image sha drift and any image not re-rendering byte-for-byte from plate+record. Stray generated elements in the plate are reviewer-judged (record cannot see them).
- Inset collage: caught directly by the inset-corner check (interior corner where a vertical and a horizontal straight strong-step segment, each >=30% of the panel dimension, meet; plant 0.926 and synthetic centre inset 0.958 vs V42 0.75, stamped pilot 0.465-0.625). Remaining gap: a small, low-contrast or feathered-edge inset can score under V42 (synthetic small inset 0.65, quadrant 0.70) and a full-width strip has no interior corner (0.50) - those stay reviewer-and-composition judged; shadow blobs/stray marks are reviewer-and-skill only (no deterministic check).
- Thin margin: lowest stamped-pilot panel 0.536 vs V38 0.50 and P3-vs-P4 (same camera) 0.468; widen the sample on the first two test rounds before graduation and re-derive V38 from them.
