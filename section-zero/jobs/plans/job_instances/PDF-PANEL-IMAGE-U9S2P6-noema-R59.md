---
type_id: PDF-PANEL-IMAGE
title: One generated panel image, composition kept
group: pdf
subgroup: production
version: 15
style_examples: true
status: draft-for-review
graduated_version: 13
graduated_at: '2026-12-19T13:01:48+00:00'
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
ready_when: 'counted_overlays (v15 multi-rig, A-1527/A-1528/A-1531/A-1535: one entry draws the standard count PER RIG via arrow_overlay spec rigs[] -- a brief naming several thirteen-arrow rigs is counted,
  never counted-empty expecting the generator to count, and counted-empty mints list no overlay-spec/record in target_files/may_create_paths; mint/audit gate C75 flags both flaws; v11, A-209; r10 owner
  fix): mint fills counted_overlays=[{element,count_key}] with EXACTLY ONE entry, draft_brief only (approved_panel always []), when the brief/prompt names an element whose count is a standards key (today
  arrow -> rig_arrow_count, V25), else []; the entry count_key must equal the count_key fill; non-empty requires injected standards carrying that count_key, standards_file plus standards_sha (sha256 of
  its bytes) pinned at mint, plans/core/pdf/arrow_overlay.py present, prompt_strike clauses that are exact substrings of prompt_file, and overlay_spec_file/overlay_record_file paths minted; empty = v9 behaviour
  unchanged. ref_kind approved_panel: the approved unit PDF at a sha whose bytes hash-match that unit''s STAMPS.md, page+panel box named at mint; ref_kind draft_brief: depends_on PDF-SEG-DRAFT instance
  DONE at sha whose panels[] record for panel_id names brief_file and prompt_file. Both: injected visual standards carry V8 image_min_px, V9 image_provenance_keys, V10 image_min_std, V38 panel_comp_min,
  V39 overlay_halo_max, V40 panel_seam_max, V42 panel_inset_max, V45 panel_lettering_max_rows and the unit''s style_category (missing any = STOP at mint)'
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
  check, look only for stray counted elements left in the plate, origin marker(s) vs rig arrow origin agreement (one marker per rig, multi-rig v15), and overlay reading as part of the scene at phone size
  (D41, no look score)'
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
- panel_lettering_max_rows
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
  path: plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png --min-w 1920 --min-h 1080 && python3 plans/core/jobs/asset_checks.py content plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png
    --min-std 12 && python3 plans/core/jobs/asset_checks.py still-ext plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png && python3 plans/core/jobs/pdf_panel_checks.py single plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png
    --max-seam 0.45 --max-inset 0.75 && python3 plans/core/jobs/pdf_panel_checks.py lettering plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png --max-rows 0
- kind: composition
  path: plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png
  check: test draft_brief != approved_panel || python3 plans/core/jobs/pdf_panel_checks.py comp plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png plans/job_instances/PDF-SEG-DRAFT-U9S2-ravi-REG53/briefs/P6.txt
    --min 0.5
- kind: overlay
  path: plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.png --min-w 1920 --min-h 1080 && ( test draft_brief = approved_panel && python3 plans/core/jobs/pdf_panel_checks.py
    halo plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.png plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png plans/job_instances/PDF-SEG-DRAFT-U9S2-ravi-REG53/briefs/P6.txt --masks
    plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-mask.png --max 0.15 || ( test draft_brief = draft_brief -a "[{\"element\":\"arrow\",\"count_key\":\"rig_arrow_count\"}]" = "[]" -a "$(sha256sum
    < plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.png)" = "$(sha256sum < plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png)" ) || ( test draft_brief = draft_brief -a "[{\"element\":\"arrow\",\"count_key\":\"rig_arrow_count\"}]"
    != "[]" && python3 plans/core/pdf/arrow_overlay.py check --record plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/overlay-record.json --image plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.png
    --plate plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png --standards plans/context/STANDARDS.draft.json --count-key rig_arrow_count ) )
- kind: provenance
  path: plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.provenance.txt
  check: python3 plans/core/jobs/asset_checks.py provenance plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.provenance.txt --require prompt,model,seed_or_id,plan_row,cite,ref_kind,composition_ref
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.provenance.txt composition_ref_sha plans/job_instances/PDF-SEG-DRAFT-U9S2-ravi-REG53/briefs/P6.txt
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.provenance.txt plate_sha plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.provenance.txt image_sha plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.png
    && ( test draft_brief = approved_panel || python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.provenance.txt prompt_sha plans/job_instances/PDF-SEG-DRAFT-U9S2-ravi-REG53/briefs/P6.prompt.txt
    ) && ( test "[{\"element\":\"arrow\",\"count_key\":\"rig_arrow_count\"}]" = "[]" || python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.provenance.txt
    overlay_record_sha plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/overlay-record.json ) && python3 plans/core/jobs/asset_checks.py counted-bind plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59.md
    plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.provenance.txt --standards "plans/context/STANDARDS.draft.json" --overlay-record "plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/overlay-record.json"
- kind: hq_note
  path: plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59.files/submit.md --instance PDF-PANEL-IMAGE-U9S2P6-noema-R59 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
drafted_by: 'Ravi v15 multi-rig counted overlay + C75 mint gate (A-1527/A-1528/A-1531/A-1535, R56/R57 BLOCKED counted-empty thirteen-arrow briefs); Ravi v13 baked-lettering gate (deviation C416: pdf_panel_checks
  lettering mode + V45 panel_lettering_max_rows, plants clean 0 rows / baked dark+pale refuse; Noema v11 counted-bind owner fix, v10 counted-overlay render A-209, v9 D41/D42 draft by Ravi)'
reviewed_by: ''
instance_id: PDF-PANEL-IMAGE-U9S2P6-noema-R59
type_version: 15
lifecycle: HELD
held_on: U9 PDF build paused pending Hadi sketch confirmation
objective: 'REGRESSION round R59 (PDF-PANEL-IMAGE v15 multi-rig counted overlay re-test; run_kind test, no star, accept_output false): panel P6 image Unit 9 S2 from DONE PDF-SEG-DRAFT-U9S2-ravi-REG53 brief/prompt
  (same input both copies; Ravi lanes Context=A TestB=B, non-maker cross-review). Aspect: every language has a direction of its own and the same idea waits in each (bateau, Boot, fune, ghayegh). Delete+remint
  of flawed R57 batch incl PENDING R57-R (A-1528/A-1531/A-1535/A-1541): counted_overlays one arrow entry, prompt_strike removes every thirteen-arrow clause, plate carries one origin marker per rig and no
  arrows, arrow_overlay rigs[] draws rig_arrow_count per rig. Distinct panel input from R58. HELD after critique: U9 PDF build paused pending Hadi sketch confirmation.'
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U9S2-ravi-REG53/draft.json
  sha: 90a271d8ae838134fa8bcc9433e627d5d670bc2d
- path: plans/job_instances/PDF-SEG-DRAFT-U9S2-ravi-REG53/briefs/P6.txt
  sha: 73b1be0b940a29390d52b51917c6a8b33f487cd4
- path: plans/job_instances/PDF-SEG-DRAFT-U9S2-ravi-REG53/briefs/P6.prompt.txt
  sha: b2f6740b1f56cf8b01e28dfb7a7987f63e965f32
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-09
  segment: S2
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59.md
- plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png
- plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.png
- plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-mask.png
- plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.provenance.txt
- plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59.files/submit.md
- plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/overlay-spec.json
- plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/overlay-record.json
target_paths: []
may_create_paths:
- plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/overlay-spec.json
- plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/overlay-record.json
depends_on_instances:
- PDF-SEG-DRAFT-U9S2-ravi-REG53
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Context-2101
claimed_at: '2026-12-20T02:03:22+00:00'
maker_run: ''
held_since: '2026-12-20T02:04:37+00:00'
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
side: noema
run_kind: test
accept_output: false
priority: 14
lead_inbox: inbox_noema
writer: Ravi
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST: 100 shared PDF-chain test jobs, distinct real input/aspect per round, exact producer dependencies; Hadi 14:15 minting never stops; Hadi 22:10-22:12 clear
  every blocked object'
ref_kind: draft_brief
composition_ref: plans/job_instances/PDF-SEG-DRAFT-U9S2-ravi-REG53/briefs/P6.txt
composition_ref_sha: 00b187abd0ebbfacfa4d3da3f42c02f10f2c71603e5c2885c6efd78c8b6c0abe
overlay_mask_file: plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-mask.png
plate_file: plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6-plate.png
image_file: plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.png
provenance_file: plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/P6.provenance.txt
draft_file: plans/job_instances/PDF-SEG-DRAFT-U9S2-ravi-REG53/draft.json
prompt_file: plans/job_instances/PDF-SEG-DRAFT-U9S2-ravi-REG53/briefs/P6.prompt.txt
brief_file: plans/job_instances/PDF-SEG-DRAFT-U9S2-ravi-REG53/briefs/P6.txt
panel_id: P6
width: 1920
height: 1080
std_min: 12
comp_min: 0.5
halo_max: 0.15
seam_max: 0.45
inset_max: 0.75
panel_lettering_max_rows: 0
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
input_space: 'unit-09 S2 P6 draft brief (PDF-SEG-DRAFT-U9S2-ravi-REG53); aspect: every language has a direction of its own, same idea waits in each (bateau, Boot, fune, ghayegh)'
same_input_reason: same P6 brief/prompt/draft/standards both copies, identical objective/source/scope; deliberate rerun of R57 input after counted-empty multi-rig batch flaw (A-1535), type v15 multi-rig
  overlay is the change under test
counted_overlays:
- element: arrow
  count_key: rig_arrow_count
count_key: rig_arrow_count
prompt_strike:
- a ring of thirteen-arrow local objects
- Each thirteen-arrow local object points its own way
overlay_spec_file: plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/overlay-spec.json
overlay_record_file: plans/job_instances/PDF-PANEL-IMAGE-U9S2P6-noema-R59/overlay-record.json
standards_file: plans/context/STANDARDS.draft.json
standards_sha: f7d817700202098d0ee408c0d717dc0a9a46651acc3a1a2204db740f7111db29
skill_path: plans/job_types/_skills/PDF-PANEL-IMAGE.skill.md
draft_sha: 90a271d8ae838134fa8bcc9433e627d5d670bc2d
prompt_sha: b2f6740b1f56cf8b01e28dfb7a7987f63e965f32
brief_sha: 73b1be0b940a29390d52b51917c6a8b33f487cd4
flaw_checks:
- name: identity-fields-match-panel
  check: input_space, same_input_reason, plate_file and overlay_mask_file name the same unit/segment/panel as scope+panel_id+objective (mint_critique audit C71 clean), and source pins equal git hash-object
    of the pinned paths
not_by:
- Context-1933
reviewer_cause: 'checks 2/5, plate/image 0-byte blob e69de29, provenance plate_sha e6dd1f5b wrong, forbidden: baked-in balloon text absent cannot verify no plate'
input_sha: 73fbaf3ba208c7171a45c4ab38e5545bc0a625db
skill_sha: 7dde73b15534ee9658281320b315fc243f2b507906d28fddf7bdfff2f2d07d7c
critique:
- pass: 1
  by: ravi-A1535-pass1
  at: '2026-12-20T02:00:44+00:00'
  verdict: clean
  note: 'pass1 A-1535: mint_critique audit findings=[] incl C75 clean; counted_overlays one arrow/rig_arrow_count entry (multi-rig v15, not counted-empty), prompt_strike exact substrings of prompt_file,
    overlay-spec/record targets now produced by counted entry (no phantom A-1531), type_version 15, predecessors INVALIDATED whole, distinct panel vs other round'
- pass: 2
  by: TestB-A1535-pass2
  at: '2026-12-20T02:02:34+00:00'
  verdict: clean
  note: 'pass2 independent A-1535: re-audit findings=[]; source pins = git blob sha1 of current DONE REG53 bytes (40-hex form, not sha256), composition_ref_sha/standards_sha = sha256 of brief/standards
    bytes, prompt_strike substrings verified in prompt_file, pair copies identical objective/source/scope/panel/counted/strike/priority, depends PDF-SEG-DRAFT-U9S2-ravi-REG53 DONE, arrow_overlay selftest
    15/15 multi-rig; HELD next on U9 sketch pause, not claimable'
minted_by: ravi
history:
- 2026-12-20T01:58:18+00:00 PLANNED->PENDING minted
- 2026-12-20T02:02:50+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-20T02:03:22+00:00 CLAIMABLE->CLAIMED by Context-2101
- 2026-12-20T02:04:07+00:00 CLAIMED->BLOCKED U9 PDF build paused pending Hadi sketch confirmation (claimed Context-2101 21:03 before hold landed; do not run)
- 2026-12-20T02:04:37+00:00 BLOCKED->HELD U9 PDF build paused pending Hadi sketch confirmation
kill_at: '2026-12-20T02:23:22+00:00'
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
run_by_other_side: ravi-Context Ravi-only second copy (Hadi 2026-12-19 16:42), claimable 0m
paired_makers:
- Context
paused_minutes: 0.0
held_count: 1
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
2. Generate the plate (3 min): approved_panel: image-to-image from composition_ref with every object, camera and free text zone restated, lettering removed and those zones kept calm, one shared light with real contact shadows, nothing pasted on, nothing added/moved; draft_brief: from the prompt file verbatim plus the style_category anchor as style reference; counted_overlays non-empty (v11, draft_brief only, exactly one entry): strike exactly the counted-element clause(s) named in prompt_strike (each an exact substring of prompt_file, auditable in provenance) and add one line asking for a single small origin marker where each counted rig starts (one marker per rig named in the brief, v15 multi-rig) plus 'no <element>s anywhere' - a generator cannot place an exact count (U7S2P4 generated 16/17/15/20 vs standard 13, A-209), so the counted element is drawn, never generated. No text in the plate (v13: the lettering check refuses a plate carrying a glyph row, either polarity; words are overlaid in step 3 / by PDF-SEG-IMAGE, never baked, D40), and counted_overlays non-empty: zero counted elements in the plate (one retry naming the stray element, then BLOCKED). Look at it: one scene (no split/inset), no stray blobs or marks; one retry with a negative line for a named artifact, then BLOCKED naming it (never a third look iteration, D41).
3. Overlay (2 min, approved_panel composite or draft_brief counted overlay): composite the reference's balloons and readout cards from the approved pixels (component mask, hole-filled, feathered), labels as ink strokes only; save the union mask as overlay_mask_file. If halo refuses because a label carries old background, re-letter that label in the approved hand-lettered style instead of cutting it. Page header and P-line captions are not this job's (they stay on the page). draft_brief: counted_overlays empty = image_file is the plate byte-for-byte; non-empty = step 3b. Lettering is PDF-SEG-IMAGE's.
3b. Counted overlay (1 min, draft_brief with counted_overlays only): write overlay_spec_file {element, origin [x,y] at the plate's origin marker, pitch_deg matching the floor, length_px, optional directions/colours} for one rig, or {element, length_px/pitch_deg defaults, rigs: [{origin [x,y] at each plate origin marker, yaw_deg for that rig's tilt, optional length_px/pitch_deg/directions/colours}, ...]} when the brief names several counted rigs (v15: every rig draws exactly the standards count from its own origin; duplicated origins refuse); run `python3 plans/core/pdf/arrow_overlay.py draw --plate <plate_file> --spec <overlay_spec_file> --standards <standards_file> --count-key <count_key> --out <image_file> --record <overlay_record_file>`; count is read from the standards key, never from the spec; image_file = plate + recorded overlay, never hand-edit it (check re-renders byte-for-byte, a painted extra element refuses).
4. Write the provenance record (1 min) (key: value lines): V9 keys + ref_kind, composition_ref, composition_ref_sha, plate_sha, image_sha (+ prompt_sha for draft_brief; counted_overlays, count_key, prompt_strike and standards_sha mirror lines exactly as minted (counted-bind parses them from the instance + provenance files, apostrophes safe) plus overlay_record_sha when non-empty); run every deliverable check until exit 0.
5. Seal (1 min): final commit with the stamp → readback at remote head → submit record in plans/job_instances/<instance_id>.files/submit.md (the side-chat agent posts the pointer; never a lead inbox).

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files (plate, image, mask, provenance, job file, submit note); no JSON compartment is written.
- Deliverable checks pass; planted: composition lost (CAL U4S1 generated panel vs approved: edge-ssim 0.04-0.15 < V38 0.50), wrong panel's reference (P1 plate vs P2 ref 0.09), half-and-half collage (seam 0.52 > V40 0.45), inset/quadrant collage (inset corner 0.926 > V42 0.75; seam alone 0.397 passes, composition alone 0.490 vs 0.50 is inside noise - Noema n-2251), cut-out labels/balloons carrying old background (halo 0.46-0.51 > V39 0.15), draft_brief image differing from its plate (counted_overlays empty), counted overlay record 12 or 14 vs standard 13, multi-rig record with one rig at 12 vs standard 13, duplicated rig origin, spec directions != standard count, arrow from a second origin / off its rig origin, two arrows within 5 deg, extra element painted on image after overlay (re-render sha), plate with generated counted elements plus overlay (stray count, reviewer reject), prompt_strike clause not a substring of prompt_file, empty strike, approved_panel with counted_overlays, a second counted entry, entry element/count_key mismatch, provenance mirror mismatch, or standards bytes drifted from the minted standards_sha / overlay record file_sha256 (counted-bind, asset_checks selftest PANEL r10 plants; arrow_overlay --selftest 15/15 incl multi-rig plants), missing ref_kind/composition_ref provenance key, composition_ref_sha not matching the reference, baked lettering in the plate (glyph row dark or pale, lettering check; synthetic clean scene 0 rows, baked text lines refuse, D42 final with overlaid words 6 rows), unfilled comp_min/halo_max/seam_max/inset_max/panel_lettering_max_rows (checker refuses), undersized/flat/wrong-extension plate, empty note - each refuses; the stamped D40 pilot panels pass (edge-ssim 0.54-0.62, halo 0.034-0.081, seam 0.23-0.40, inset corner 0.465-0.625 < V42 0.75).

## 5. Report + git stamp
Subject: `<instance_id> panel image (one generated image, composition kept)`
Trailers: `Job-Type: PDF-PANEL-IMAGE@v15` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Counted element: generated count is never trusted; overlay check refuses count != standards key per rig, duplicated rig origin, arrow off its rig origin, second origin, <5 deg separation, plate/image sha drift and any image not re-rendering byte-for-byte from plate+record. Stray generated elements in the plate are reviewer-judged (record cannot see them).
- Inset collage: caught directly by the inset-corner check (interior corner where a vertical and a horizontal straight strong-step segment, each >=30% of the panel dimension, meet; plant 0.926 and synthetic centre inset 0.958 vs V42 0.75, stamped pilot 0.465-0.625). Remaining gap: a small, low-contrast or feathered-edge inset can score under V42 (synthetic small inset 0.65, quadrant 0.70) and a full-width strip has no interior corner (0.50) - those stay reviewer-and-composition judged; shadow blobs/stray marks are reviewer-and-skill only (no deterministic check).
- Baked lettering (v13, C416): lettering check counts glyph rows (>=6 glyph-sized ink components on a baseline, dark or pale); a plate over V45 panel_lettering_max_rows refuses. Remaining gap: lettering under ~1.2% of panel height or fewer than 6 glyphs per baseline stays reviewer-and-skill judged; a legit row of six similar small objects can trip it - regenerate once, then BLOCKED naming the row.
- Thin margin: lowest stamped-pilot panel 0.536 vs V38 0.50 and P3-vs-P4 (same camera) 0.468; widen the sample on the first two test rounds before graduation and re-derive V38 from them.
