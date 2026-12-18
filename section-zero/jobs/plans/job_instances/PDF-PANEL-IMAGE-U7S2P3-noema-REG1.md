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
  path: plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-plate.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-plate.png --min-w 1920 --min-h 1080 && python3 plans/core/jobs/asset_checks.py content plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-plate.png
    --min-std 12 && python3 plans/core/jobs/asset_checks.py still-ext plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-plate.png && python3 plans/core/jobs/pdf_panel_checks.py single plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-plate.png
    --max-seam 0.45 --max-inset 0.75
- kind: composition
  path: plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-plate.png
  check: test draft_brief != approved_panel || python3 plans/core/jobs/pdf_panel_checks.py comp plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-plate.png plans/job_instances/PDF-SEG-DRAFT-U7S2-ravi-PROD/briefs/P3.txt
    --min 0.5
- kind: overlay
  path: plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.png --min-w 1920 --min-h 1080 && ( test draft_brief = approved_panel && python3 plans/core/jobs/pdf_panel_checks.py
    halo plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.png plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-plate.png plans/job_instances/PDF-SEG-DRAFT-U7S2-ravi-PROD/briefs/P3.txt --masks
    plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-mask.png --max 0.15 || test draft_brief = draft_brief -a "$(sha256sum < plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.png)" = "$(sha256sum
    < plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-plate.png)" )
- kind: provenance
  path: plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.provenance.txt
  check: python3 plans/core/jobs/asset_checks.py provenance plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.provenance.txt --require prompt,model,seed_or_id,plan_row,cite,ref_kind,composition_ref
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.provenance.txt composition_ref_sha plans/job_instances/PDF-SEG-DRAFT-U7S2-ravi-PROD/briefs/P3.txt
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.provenance.txt plate_sha plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-plate.png
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.provenance.txt image_sha plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.png
    && ( test draft_brief = approved_panel || python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.provenance.txt prompt_sha plans/job_instances/PDF-SEG-DRAFT-U7S2-ravi-PROD/briefs/P3.prompt.txt
    )
- kind: hq_note
  path: plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1.files/submit.md --instance PDF-PANEL-IMAGE-U7S2P3-noema-REG1 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
drafted_by: Ravi (D41/D42 v-next draft, Noema's view owed)
reviewed_by: ''
instance_id: PDF-PANEL-IMAGE-U7S2P3-noema-REG1
type_version: 9
lifecycle: KILLED
held_on: ''
objective: 'REGRESSION (graduated PDF-PANEL-IMAGE v9, no star, accept_output false, test output not accepted into production without lead re-check; FAIL reopens type as proposal to Noema): regression round
  1 objective: first owed draft_brief panel of unit-07 (S2P3, coverage owed-after-calibration C173, draft DONE) generated from brief+prompt with COMPUTER SPACE style anchors, no lettering in plate, composition/free
  text zones from the brief. Same input both sides. ref_kind draft_brief; composition_ref is the brief_file (composition source for draft_brief per type step 1; no approved U7 panel exists - v9 draft_brief
  composition_ref convention flagged for Noema, CAL example used an approved crop). Numbers from STANDARDS.draft.json: width/height 1920x1080 V8 image_min_px, std_min 12 V10, comp_min 0.5 V38, halo_max
  0.15 V39, seam_max 0.45 V40, inset_max 0.75 V42, style_category map V41 (unit-07 COMPUTER SPACE). overlay_mask_file unused for draft_brief; image_file = plate byte-for-byte.'
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U7S2-ravi-PROD/draft.json
  sha: f33f6280aae68cb01b66c3624b54a3b6b6469c9d
- path: plans/job_instances/PDF-SEG-DRAFT-U7S2-ravi-PROD/briefs/P3.txt
  sha: 0858be3987b2cf53be49f271253e1b17701f236d
- path: plans/job_instances/PDF-SEG-DRAFT-U7S2-ravi-PROD/briefs/P3.prompt.txt
  sha: e25e73943862d4e6cbf27752061f0599c2280a0f
- path: plans/context/STANDARDS.draft.json
  sha: 0223e06ee19c997e3a7c9e4ce6af7f8bb8b403d4
scope:
  video: section-zero
  unit: unit-07
  segment: S2
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1.md
- plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-plate.png
- plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.png
- plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-mask.png
- plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.provenance.txt
- plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1.files/submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEG-DRAFT-U7S2-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
maker_run: ''
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 2
side: noema
run_kind: test
accept_output: false
writer: Ravi
lead_inbox: inbox_noema
priority: 14
hadi_exception: 'Hadi 2026-12-16 23:38-23:42 PDF focus: all 14 PDF-system types tested incl graduated, first block next two rounds both sides in git within the hour, real owed input, regression earns no
  star, FAIL reopens type (proposal to Noema, not settled)'
ref_kind: draft_brief
composition_ref: plans/job_instances/PDF-SEG-DRAFT-U7S2-ravi-PROD/briefs/P3.txt
composition_ref_sha: 0858be3987b2cf53be49f271253e1b17701f236d
overlay_mask_file: plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-mask.png
plate_file: plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3-plate.png
image_file: plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.png
provenance_file: plans/job_instances/PDF-PANEL-IMAGE-U7S2P3-noema-REG1/P3.provenance.txt
draft_file: plans/job_instances/PDF-SEG-DRAFT-U7S2-ravi-PROD/draft.json
prompt_file: plans/job_instances/PDF-SEG-DRAFT-U7S2-ravi-PROD/briefs/P3.prompt.txt
brief_file: plans/job_instances/PDF-SEG-DRAFT-U7S2-ravi-PROD/briefs/P3.txt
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
input_sha: ef894f2e6f4237902079e32d5fd9c41c47a84316
history:
- 2026-12-17T05:04:55+00:00 PLANNED->PENDING minted
- 2026-12-17T05:06:36+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-17T08:12:50+00:00 CLAIMABLE->CLAIMED by Reviews-0238
- 2026-12-17T08:34:44+00:00 CLAIMED->KILLED passed kill_at 2026-12-17T08:32:50+00:00 (20 min)
- '2026-12-18T08:23:02+00:00 KILLED->CLAIMABLE inputs ready reactivate noema-pipeline-next0270 attempts 0->1 claim fields cleared, pair PDF-PANEL-IMAGE-U7S2P3-ravi-REG1 DONE identical input_sha, skill_sha
  injected-body verified equal both copies, dep SEG-DRAFT U7S2-ravi-PROD DONE, volatile STANDARDS.draft repin adc2efa65dbe->639904e5b24e; change named at kill: different worker claims within kill window,
  never merge partial (expired claim Reviews-0238, no seal)'
- 2026-12-18T08:28:02+00:00 CLAIMABLE->CLAIMED by Forward-0318
- 2026-12-18T10:52:23+00:00 CLAIMED->KILLED passed kill_at 2026-12-18T08:48:02+00:00 (20 min)
- 2026-12-18T10:55:52+00:00 KILLED->ESCALATED killed twice
- '2026-12-18T10:56:00+00:00 ESCALATED->HELD ESCALATED killed twice claim-without-execution (Reviews-0238 2026-12-17, Forward-0318 claimed 2026-12-18T08:28Z past kill_at 08:48Z, no seal/deliverables either
  attempt; pair ravi REG1 DONE identical input, type/input not fault): reactivate only Noema main-pipeline same-wake executing session with lane_wake executed, different worker, never merge partial'
- '2026-12-18T13:04:09+00:00 HELD->CLAIMABLE attempt 2: TLDR-0753h blocked-clearing: escalated HELD since 2026-12-18T10:56Z (>2h, past 30min deadline); root cause claim-without-execution twice (Reviews-0238,
  Forward-0318), type/input not fault, pair ravi REG1 DONE identical input; change: claim fields cleared, next claim must be a different worker in an executing session running lane_wake (never Reviews-0238/Forward-0318,
  never merge partial); claim-deadline fallback applies if unclaimed 30min'
- 2026-12-18T14:12:48+00:00 CLAIMABLE->CLAIMED by Forward-0903 (executing session, different worker, sources verified at head 57b6f086)
- 2026-12-18T14:39:26+00:00 CLAIMED->KILLED passed kill_at 2026-12-18T14:32:48+00:00 (20 min)
killed_count: 3
held_count: 1
chain_strikes: 0
critique:
- pass: 1
  by: Production
  at: '2026-12-18T10:58:08+00:00'
  verdict: flagged
  note: 'Production 0555 pass1: audit C3 paired ravi REG1 pins STANDARDS.draft.json at different sha + C9 pinned v9 < current v13; instance HELD escalated killed twice claim-without-execution, held_on exact
    (reactivate only Noema main-pipeline same-wake executing session, different worker, never merge partial); inputs draft.json/brief/prompt named with shas, objective distinct draft_brief S2P3; not claimable
    as minted - remint/reactivate at current version by owner, do not run unchanged'
  side: ravi
- pass: 2
  by: TestB
  at: '2026-12-18T11:32:30+00:00'
  verdict: flagged
  note: 'TestB pass2 fallback: audit C3 paired ravi REG1 pins STANDARDS.draft.json at different sha (noema 639904e5 vs ravi adc2efa6) so same-input broken; C9 pinned v9<current v13 (objective says graduated-v9
    regression, needs owner confirm pin still intended); lifecycle HELD escalated killed twice, held_on reactivate only Noema main-pipeline same-wake executing session, pair ravi DONE; brief/prompt/draft
    sources exist. Cannot run as-is; owner fix standards pin + reactivation path before claimable.'
  side: ravi
  pass2_by_fallback: true
- pass: 3
  by: Context
  at: '2026-12-18T12:12:30+00:00'
  verdict: flagged
  note: 'Context 0709 pass3 fallback: audit C3 paired ravi REG1 pins STANDARDS.draft.json at different sha (noema 639904e5 vs ravi adc2efa6), C9 pinned v9 < current v13; lifecycle HELD escalated killed
    twice claim-without-execution, held_on reactivate only Noema main-pipeline same-wake executing session with different worker, pair ravi DONE; dependency PDF-SEG-DRAFT-U7S2-ravi-PROD DONE and draft/brief/prompt
    sources exist naming P3. Cannot run or approve unchanged; owner must fix same-input standards pin/version intent and reactivation path before claimable.'
  side: ravi
  pass2_by_fallback: true
- pass: 4
  by: Execute
  at: '2026-12-18T13:53:57+00:00'
  verdict: flagged
  note: 'Execute 0846 critique pass4: audit C1 source missing draft.json+briefs/P3.txt+briefs/P3.prompt.txt under PDF-SEG-DRAFT-U7S2-ravi-PROD; C3 paired ravi REG1 pins STANDARDS.draft.json at different
    sha; C9 pinned v9<current v13; C43 held_since None; C51 no skill pin (convention sha 47434c0c59c6). CLAIMABLE but unrunnable as minted; owner lead remint/repin, lane does not hand-edit.'
  side: noema
attempt_history:
- id: PDF-PANEL-IMAGE-U7S2P3-noema-REG1
  by: Forward-0318
  at: '2026-12-18T13:04:09+00:00'
  verdict: killed/reactivated
  cause: 'TLDR-0753h blocked-clearing: escalated HELD since 2026-12-18T10:56Z (>2h, past 30min deadline); root cause claim-without-execution twice (Reviews-0238, Forward-0318), type/input not fault, pair
    ravi REG1 DONE identical input; change: claim fields cleared, next claim must be a different worker in an executing session running lane_wake (never Reviews-0238/Forward-0318, never merge partial);
    claim-deadline fallback applies if unclaimed 30min'
changes:
- 'TLDR-0753h blocked-clearing: escalated HELD since 2026-12-18T10:56Z (>2h, past 30min deadline); root cause claim-without-execution twice (Reviews-0238, Forward-0318), type/input not fault, pair ravi
  REG1 DONE identical input; change: claim fields cleared, next claim must be a different worker in an executing session running lane_wake (never Reviews-0238/Forward-0318, never merge partial); claim-deadline
  fallback applies if unclaimed 30min'
claimed_by: Forward-0903
claimed_at: '2026-12-18T14:12:48+00:00'
kill_at: '2026-12-18T14:32:48+00:00'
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
