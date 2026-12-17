---
type_id: PDF-PANEL-IMAGE
title: One generated panel image, composition kept
group: pdf
subgroup: production
version: 9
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
  path: plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-plate.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-plate.png --min-w 1920 --min-h 1080 && python3 plans/core/jobs/asset_checks.py content plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-plate.png
    --min-std 12 && python3 plans/core/jobs/asset_checks.py still-ext plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-plate.png && python3 plans/core/jobs/pdf_panel_checks.py single plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-plate.png
    --max-seam 0.45 --max-inset 0.75
- kind: composition
  path: plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-plate.png
  check: test draft_brief != approved_panel || python3 plans/core/jobs/pdf_panel_checks.py comp plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-plate.png plans/job_instances/PDF-SEG-DRAFT-U7S4-ravi-PROD/briefs/P12.txt
    --min 0.5
- kind: overlay
  path: plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.png --min-w 1920 --min-h 1080 && ( test draft_brief = approved_panel && python3 plans/core/jobs/pdf_panel_checks.py
    halo plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.png plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-plate.png plans/job_instances/PDF-SEG-DRAFT-U7S4-ravi-PROD/briefs/P12.txt
    --masks plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-mask.png --max 0.15 || test draft_brief = draft_brief -a "$(sha256sum < plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.png)"
    = "$(sha256sum < plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-plate.png)" )
- kind: provenance
  path: plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.provenance.txt
  check: python3 plans/core/jobs/asset_checks.py provenance plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.provenance.txt --require prompt,model,seed_or_id,plan_row,cite,ref_kind,composition_ref
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.provenance.txt composition_ref_sha plans/job_instances/PDF-SEG-DRAFT-U7S4-ravi-PROD/briefs/P12.txt
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.provenance.txt plate_sha plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-plate.png
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.provenance.txt image_sha plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.png
    && ( test draft_brief = approved_panel || python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.provenance.txt prompt_sha plans/job_instances/PDF-SEG-DRAFT-U7S4-ravi-PROD/briefs/P12.prompt.txt
    )
- kind: hq_note
  path: plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3.files/submit.md --instance PDF-PANEL-IMAGE-U7S4P12-noema-REG3 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
drafted_by: Ravi (D41/D42 v-next draft, Noema's view owed)
reviewed_by: ''
instance_id: PDF-PANEL-IMAGE-U7S4P12-noema-REG3
type_version: 9
lifecycle: DONE
held_on: ''
objective: 'REGRESSION (graduated PDF-PANEL-IMAGE v9, no star, accept_output false, test output not accepted into production; FAIL reopens type as proposal to Noema): regression round 3 objective: completes
  unit-07 for the PDF push - segment S4 panel P12 (S4 = P9-P12 on PDF-SEGMENT-U7-ravi-R4, the one producer chain every U7 CONTEXT/DRAFT PROD and REG round uses; draft PDF-SEG-DRAFT-U7S4-ravi-PROD DONE),
  generated from brief+prompt with COMPUTER SPACE style anchors, no lettering in plate, composition/free text zones from the brief. Same input both sides. ref_kind draft_brief; composition_ref is the brief_file.
  Numbers from STANDARDS.draft.json: 1920x1080 V8, std_min 12 V10, comp_min 0.5 V38, halo_max 0.15 V39, seam_max 0.45 V40, inset_max 0.75 V42, style_category V41 (unit-07 COMPUTER SPACE). image_file = plate
  byte-for-byte. A-209 count floor: approved U5 arrow panels count exactly 13 heads (3 panels measured 13/13/13); U7S2P4 plates counted 16/17 because homes grew extra arrows. For this panel append to the
  prompt: ''Exactly thirteen arrows in total, every one starting at the single glowing origin point; the boat, the house and the clusters carry no arrows, no arrowheads and no pointers of their own.'' Count
  heads before sealing; not 13 after one retry = BLOCKED.'
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U7S4-ravi-PROD/draft.json
  sha: 697a7dd25542d8d52c9233176d4f53b816969f37
- path: plans/job_instances/PDF-SEG-DRAFT-U7S4-ravi-PROD/briefs/P12.txt
  sha: 00517a4b341bfff21a11f20f8d8898ac68653b84
- path: plans/job_instances/PDF-SEG-DRAFT-U7S4-ravi-PROD/briefs/P12.prompt.txt
  sha: 826f084beaf3fa46a775cd5c9f060284fe93314d
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-07
  segment: S4
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3.md
- plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-plate.png
- plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.png
- plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-mask.png
- plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.provenance.txt
- plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEG-DRAFT-U7S4-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-0612
claimed_at: '2026-12-17T11:13:39+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-17T11:15:53+00:00'
own_minutes: 2.2
attempts: 0
side: noema
run_kind: test
priority: 14
lead_inbox: inbox_noema
writer: Ravi
minted_by: ravi
accept_output: false
hadi_exception: Hadi 2026-12-17 01:46 mint-all (D67) + 02:15 reservoir
ref_kind: draft_brief
composition_ref: plans/job_instances/PDF-SEG-DRAFT-U7S4-ravi-PROD/briefs/P12.txt
composition_ref_sha: 00517a4b341bfff21a11f20f8d8898ac68653b84
overlay_mask_file: plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-mask.png
plate_file: plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12-plate.png
image_file: plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.png
provenance_file: plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.provenance.txt
draft_file: plans/job_instances/PDF-SEG-DRAFT-U7S4-ravi-PROD/draft.json
prompt_file: plans/job_instances/PDF-SEG-DRAFT-U7S4-ravi-PROD/briefs/P12.prompt.txt
brief_file: plans/job_instances/PDF-SEG-DRAFT-U7S4-ravi-PROD/briefs/P12.txt
panel_id: P12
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
input_sha: 76898e8e4ba9e2d5bc22d8e60e34ff36cd4de84a
critique:
- pass: 1
  by: W1-ravi
  at: '2026-12-17T08:02:56+00:00'
  verdict: clean
  note: 'W1 pass 1: inputs exist at tree (PDF-SEG-DRAFT-U7S4-ravi-PROD DONE draft.json + briefs/P12.txt/.prompt.txt blob pins recomputed, STANDARDS.draft.json pinned at current blob), one producer chain
    PDF-SEGMENT-U7-ravi-R4 (S4=P9-P12), same input both sides (paired copy minted), distinct objective (U7 S4 never run), held_on empty correct (draft DONE), priority 14 as S3 panels, PDF focus, type v9
    current; mint_critique audit clean; P12 carries A-209 13-head floor'
  side: ravi
- pass: 2
  by: noema-queueR392
  at: '2026-12-17T10:09:03+00:00'
  verdict: clean
  note: 'pass2 Noema: 4/4 source pins match fresh tree 24a1a113 (draft.json, brief, prompt, STANDARDS.draft 51d0bd76), pair ravi copy same input_sha, embedded version 9 = type_version 9 = graduated v9,
    targets side-named no pair overlap, held_on empty, accept_output false'
  side: noema
history:
- 2026-12-17T08:01:31+00:00 PLANNED->PENDING minted
- 2026-12-17T10:13:18+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-17T11:13:39+00:00 CLAIMABLE->CLAIMED by TestB-0612
- 2026-12-17T11:15:53+00:00 CLAIMED->RUNNING
- 2026-12-17T11:15:53+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.png
- 2026-12-17T11:17:31+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
- 2026-12-17T11:20:33+00:00 IN_REVIEW->DONE
kill_at: '2026-12-17T11:33:39+00:00'
skill_path: plans/job_types/_skills/PDF-PANEL-IMAGE.skill.md
skill_sha: 47434c0c59c689508494bd523cf3cb65ea9ca699fda64c1c6dd537f29755b777
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
run_by_other_side: ravi-TestB after 60m claim deadline
paired_makers:
- TestB
- Production
seal_output: plans/job_instances/PDF-PANEL-IMAGE-U7S4P12-noema-REG3/P12.png
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: checks 5/5 plate 13 arrows
  at: '2026-12-17T11:17:31+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-17T11:17:31+00:00'
reviewed_at: '2026-12-17T11:20:33+00:00'
review_wait_minutes: 4.7
review:
  by: ravi-sprint0617
  verdict: 'yes'
  evidence: 'cross-review sprint0617: checks rerun 5/5 exit0; plate viewed vs brief P12: exactly 13 arrowheads counted fanning from one glowing origin, small boat+house beside origin, four family clusters
    nature/made/describing/people-doing wide, broad empty dark void, flat comic computer-space no text/water/photo; partner ravi-REG3 DONE; run_by_other_side TestB-0612 per TLDR-B0612 other-side claim-deadline
    stamp'
  at: '2026-12-17T11:20:33+00:00'
---

# PDF-PANEL-IMAGE — One generated panel image, composition kept

## 1. Start
Make ONE generated image for one panel whose composition comes from a reference, then put the words back on top. Hadi D40 (2026-12-16 16:24): each PDF panel is one generated image, aesthetically clean, with text, notes, labels and readouts overlaid in the approved composition style, never a collage of screenshots. Hadi D41 (16:46): the PDF is a starting point; the gate at this layer is composition kept and text legible, no look polish; fine look and per-object consistency are made later at the asset layer (e.g. the tray made once and tweaked to the PDF's light). Hadi D42 (16:48): the stamped U4 p2 pilot is the skill's good example so every PDF the graduated chain makes inherits the look. Two reference kinds: approved_panel (remake of an approved U1-U5 panel; composition and overlays from that panel) and draft_brief (a new unit; composition from the PDF-SEG-DRAFT brief, style from the unit's style_category anchors). A/B role: none; a rerun on the same panel refuses (plate exists).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. instance front matter, ref_kind and the composition_ref at its minted sha (approved_panel: the crop of the panel interior from the STAMPS-matched approved PDF; draft_brief: the brief_file + prompt_file named by the draft's panels[] record)
2. the injected PDF-PANEL-IMAGE skill: D42 good example (stamped pilot) and bad example (flat pasted-collage lighting), forbidden traits
3. the unit's style_category from video.json standards and its approved anchor pair (WORKSHOP U1-U4 / COMPUTER SPACE U5) - style reference only, never a composition to copy
4. injected visual standards V8 V9 V10 V38 V39 V40 V42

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
