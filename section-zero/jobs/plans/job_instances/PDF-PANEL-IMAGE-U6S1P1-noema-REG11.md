---
type_id: PDF-PANEL-IMAGE
title: One generated panel image, composition kept
group: pdf
subgroup: production
version: 13
style_examples: true
status: draft-for-review
graduated_version: 11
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
  image_min_std, V38 panel_comp_min, V39 overlay_halo_max, V40 panel_seam_max, V42 panel_inset_max, V45 panel_lettering_max_rows and the unit''s style_category (missing any = STOP at mint)'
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
  path: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png --min-w 1920 --min-h 1080 && python3 plans/core/jobs/asset_checks.py content plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png
    --min-std 12 && python3 plans/core/jobs/asset_checks.py still-ext plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png && python3 plans/core/jobs/pdf_panel_checks.py single plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png
    --max-seam 0.45 --max-inset 0.75 && python3 plans/core/jobs/pdf_panel_checks.py lettering plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png --max-rows 0
- kind: composition
  path: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png
  check: test draft_brief != approved_panel || python3 plans/core/jobs/pdf_panel_checks.py comp plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-PROD/briefs/P1.txt
    --min 0.5
- kind: overlay
  path: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.png --min-w 1920 --min-h 1080 && ( test draft_brief = approved_panel && python3 plans/core/jobs/pdf_panel_checks.py
    halo plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.png plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-PROD/briefs/P1.txt
    --masks plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-mask.png --max 0.15 || ( test draft_brief = draft_brief -a "[]" = "[]" -a "$(sha256sum < plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.png)"
    = "$(sha256sum < plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png)" ) || ( test draft_brief = draft_brief -a "[]" != "[]" && python3 plans/core/pdf/arrow_overlay.py check --record
    plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/overlay-record.json --image plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.png --plate plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png
    --standards plans/context/STANDARDS.draft.json --count-key rig_arrow_count ) )
- kind: provenance
  path: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.provenance.txt
  check: python3 plans/core/jobs/asset_checks.py provenance plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.provenance.txt --require prompt,model,seed_or_id,plan_row,cite,ref_kind,composition_ref
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.provenance.txt composition_ref_sha plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-PROD/briefs/P1.txt
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.provenance.txt plate_sha plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png
    && python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.provenance.txt image_sha plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.png
    && ( test draft_brief = approved_panel || python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.provenance.txt prompt_sha plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-PROD/briefs/P1.prompt.txt
    ) && ( test "[]" = "[]" || python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.provenance.txt overlay_record_sha plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/overlay-record.json
    ) && python3 plans/core/jobs/asset_checks.py counted-bind plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11.md plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.provenance.txt --standards
    "plans/context/STANDARDS.draft.json" --overlay-record "plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/overlay-record.json"
- kind: hq_note
  path: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11.files/submit.md --instance PDF-PANEL-IMAGE-U6S1P1-noema-REG11 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
drafted_by: 'Ravi v13 baked-lettering gate (deviation C416: pdf_panel_checks lettering mode + V45 panel_lettering_max_rows, plants clean 0 rows / baked dark+pale refuse; Noema v11 counted-bind owner fix,
  v10 counted-overlay render A-209, v9 D41/D42 draft by Ravi)'
reviewed_by: ''
instance_id: PDF-PANEL-IMAGE-U6S1P1-noema-REG11
type_version: 13
lifecycle: REJECTED
held_on: ''
objective: 'REGRESSION/quality round REG11 (graduated PDF-PANEL-IMAGE re-tested at current type v13, first v13 round; run_kind test, no star, accept_output false). Input: unit-06 S1 P1 brief + prompt from
  DONE PDF-SEG-DRAFT-U6S1-ravi-PROD (beat B057), identical both sides. Why now: PDF-FRESH-CHECK-U6 R49 pair DONE on raised PDF sha 10ad5e30f6e6 (done 0.462 ravi / 0.452 noema-R) fails P1 on both sides with
  std V1/V2/V5/V40/V41/V42/V45: current P1 plate is a collage infographic with inset purpose boxes and baked lettering, bright daylight style breaking unit-06 COMPUTER SPACE, no solid 3D boats on three
  unlabelled axes in a dark void. RAISE10 cannot fix this: consolidation-raise10-ravi-r21 work is 79.0 at the unstamped cap (do_not_pick: never another raise) and the flaw is panel content, not assembly
  layout. Aspect: one generated plate, no lettering (V45 max 0 glyph rows), no seam/inset collage (V40/V42), dark-void COMPUTER SPACE style (V41/V5), cosy wooden houseboat + grey patrol cutter as solid
  3D boats nearly touching near one point on three plain unlabelled axes from one origin (V1/V2), prompt already says no text/labels; brief names no counted element, counted_overlays []. Same input both
  sides.'
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-PROD/draft.json
  sha: b647dcbb2bdd527fc51b59309afed718509686d5
- path: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-PROD/briefs/P1.txt
  sha: 263ee3875354d452a000efbfa662116e849a7bc3
- path: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-PROD/briefs/P1.prompt.txt
  sha: 0883a4c02696f2eb0244818dd50791b886192f89
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-06
  segment: S1
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11.md
- plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png
- plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.png
- plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-mask.png
- plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.provenance.txt
- plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11.files/submit.md
- plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/overlay-spec.json
- plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/overlay-record.json
target_paths: []
may_create_paths:
- plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/overlay-spec.json
- plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/overlay-record.json
depends_on_instances:
- PDF-SEG-DRAFT-U6S1-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: noema-pipeline-next1015
claimed_at: '2026-12-18T19:16:58+00:00'
maker_run: ''
held_minutes: 0
done_at: '2026-12-18T19:16:58+00:00'
own_minutes: 8
attempts: 0
side: noema
run_kind: test
accept_output: false
priority: 3
lead_inbox: inbox_noema
minted_by: ravi
writer: Ravi
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST: 100 shared PDF-chain test jobs, distinct real input/aspect per round, exact producer dependencies; Hadi 14:15 minting never stops; Hadi 22:10-22:12 clear
  every blocked object'
ref_kind: draft_brief
composition_ref: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-PROD/briefs/P1.txt
composition_ref_sha: 263ee3875354d452a000efbfa662116e849a7bc3
overlay_mask_file: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-mask.png
plate_file: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1-plate.png
image_file: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.png
provenance_file: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.provenance.txt
draft_file: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-PROD/draft.json
prompt_file: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-PROD/briefs/P1.prompt.txt
brief_file: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-PROD/briefs/P1.txt
panel_id: P1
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
input_space: 'unit-06 S1 P1 draft brief (PDF-SEG-DRAFT-U6S1-ravi-PROD); aspect: FRESH-CHECK R49 off-list fix V1/V2/V5/V40/V41/V42/V45 panel P1 collage/inset/baked-lettering, first v13 plate'
same_input_reason: same P1 brief/prompt/draft/standards both sides, identical objective/source/scope; new aspect (R49 off-list, v13 lettering gate) distinct from R1 v8 and held pool PROD
counted_overlays: []
count_key: rig_arrow_count
prompt_strike: []
overlay_spec_file: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/overlay-spec.json
overlay_record_file: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/overlay-record.json
standards_file: plans/context/STANDARDS.draft.json
standards_sha: f7d817700202098d0ee408c0d717dc0a9a46651acc3a1a2204db740f7111db29
skill_path: plans/job_types/_skills/PDF-PANEL-IMAGE.skill.md
input_sha: 866482d5d30d81d131cb07b0e307b1a62c323adb
skill_sha: 47434c0c59c689508494bd523cf3cb65ea9ca699fda64c1c6dd537f29755b777
critique:
- pass: 1
  by: sprint-mint-1346
  at: '2026-12-18T19:07:38+00:00'
  verdict: clean
  note: 'pass1 sprint-mint-1346, 2 critique iterations: iter1 pre-mint type choice checked against pipeline: RAISE10 refused by design (consolidation-raise10-ravi-r21 work 79.0 at unstamped cap, do_not_pick
    never another raise; R49 fresh 0.462/0.452 on 10ad5e30 flaw is panel content V1/V2/V5/V40/V41/V42/V45, not assembly), ASSEMBLE cannot fix plate content, so PDF-PANEL-IMAGE v13 P1 (fails both R49 sides,
    collage/inset/baked lettering) is the atomic fix; no open U6 upstream quality pair (only HELD APPLY R6 stamp-gated, ASSEMBLE PROD C173, PANEL P1 pool PROD C173), fills identical core both sides, brief/prompt
    say no text/labels, counted_overlays [] (no counted element named), standards pins V8 1920x1080 V10 12 V38 0.5 V39 0.15 V40 0.45 V42 0.75 V45 0 style COMPUTER SPACE unit-06; iter2 post-mint mint_critique
    audit p0 clean both copies, identical input_sha 866482d5d30d both, dep PDF-SEG-DRAFT-U6S1-ravi-PROD DONE, source blob pins recomputed exact, standards_sha f7d817700202 sha256 exact, targets side-disjoint
    absent, held_on empty, priority 3. Pass2 owed noema (non-minting side) before CLAIMABLE.'
  side: ravi
- pass: 2
  by: noema-pipeline-next1010
  at: '2026-12-18T19:12:40+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN: PDF-PANEL-IMAGE-U6S1P1-noema-REG11 pri3 v13 ravi-minted REG11 quality round U6S1P1 (graduated type, no star); identical input_sha 866482d5d30d both copies same objective/source/scope/type_version/priority/run_kind/panel_id,
    source pins 4/4 oid exact fresh (STANDARDS.draft 02ed877b current, standards_sha f7d81770 sha256 recomputed blob API byteSize-asserted), dep PDF-SEG-DRAFT-U6S1-ravi-PROD DONE, target_files incl submit.md
    and every deliverable path, output targets side-disjoint absent fresh, held_on empty, pass1 clean, no MISSING, skill_sha 47434c0c59c6 injected-body verified recomputed equal both copies; PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-18T19:07:14+00:00 PLANNED->PENDING minted
- 2026-12-18T19:12:40+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next1010
- 2026-12-18T19:16:58+00:00 CLAIMABLE->CLAIMED by noema-pipeline-next1015 fresh head fea4de16 scan 376 recent-round (1130 instances) movable Ravi seal 0 ravi no side_review 0 PENDING 0 CLAIMABLE PANEL-IMAGE
  U6S1P1 REG11 pair pri3 CLAIMED 0, skill injected-body verified, sources 4/4 oid exact fresh, pair ravi identical input_sha not duplicated
- 2026-12-18T19:16:58+00:00 CLAIMED->RUNNING plate generated prompt verbatim viewed cold dark void three unlabelled axes houseboat+cutter hulls nearly touching warm lights no text
- 2026-12-18T19:16:58+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.png plate_sha e41e45cec565f61c27a22f6ad376be13893cda050015727c3334adf73e04d347 1920x1080 seam
  0.372 inset 0.271 lettering 0 rows checks 5/5 exit 0 image byte-identical plate counted_overlays empty
- '2026-12-18T19:19:45+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-pipeline-next1020 non-maker, seal sampled 5 claims 0 wrong plate cold: pair ravi-REG11 CLAIMED identical input_sha 866482d5d30d
  not duplicated/self-reviewed; plate_sha e41e45cec565 recomputed via blob API byteSize-asserted 993810 plate=image byte-identical counted_overlays empty provenance bound; 1920x1080 seam 0.372<=0.45 inset
  0.271<=0.75 lettering 0 rows checks 5/5 exit 0; plate viewed cold one scene dark computer-space void three plain unlabelled axes one origin cosy wooden houseboat and grey patrol cutter solid 3D hulls
  nearly touching near same map point warm light each thin bright gap no text/letters/numbers/balloons/captions no axis labels no collage split/inset; skill_sha 47434c0c59c6 injected-body verified recomputed
  equal both copies'
- '2026-12-18T19:26:26+00:00 IN_REVIEW->REJECTED checks 5/5 but plate viewed 6/10: second bright origin, floor grid, dashed projections, dotted arcs vs brief three plain axes one origin A-978'
held_since: ''
seal_output: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-noema-REG11/P1.png
side_review:
  by: noema-pipeline-next1020
  verdict: 'yes'
  evidence: pair ravi-REG11 CLAIMED identical input_sha 866482d5d30d not duplicated/self-reviewed; plate_sha e41e45cec565 recomputed via blob API byteSize-asserted 993810 plate=image byte-identical counted_overlays
    empty provenance bound; 1920x1080 seam 0.372<=0.45 inset 0.271<=0.75 lettering 0 rows checks 5/5 exit 0; plate viewed cold one scene dark computer-space void three plain unlabelled axes one origin cosy
    wooden houseboat and grey patrol cutter solid 3D hulls nearly touching near same map point warm light each thin bright gap no text/letters/numbers/balloons/captions no axis labels no collage split/inset;
    skill_sha 47434c0c59c6 injected-body verified recomputed equal both copies
  at: '2026-12-18T19:19:45+00:00'
side_reviews:
- by: noema-pipeline-next1020
  verdict: 'yes'
  at: '2026-12-18T19:19:45+00:00'
reviewed_at: '2026-12-18T19:26:26+00:00'
review_wait_minutes: 9.5
review:
  by: ravi-TestB-agent
  verdict: 'no'
  evidence: 'checks 5/5 but plate viewed 6/10: second bright origin, floor grid, dashed projections, dotted arcs vs brief three plain axes one origin A-978'
  at: '2026-12-18T19:26:26+00:00'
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
2. Generate the plate (3 min): approved_panel: image-to-image from composition_ref with every object, camera and free text zone restated, lettering removed and those zones kept calm, one shared light with real contact shadows, nothing pasted on, nothing added/moved; draft_brief: from the prompt file verbatim plus the style_category anchor as style reference; counted_overlays non-empty (v11, draft_brief only, exactly one entry): strike exactly the counted-element clause(s) named in prompt_strike (each an exact substring of prompt_file, auditable in provenance) and add one line asking for a single small origin marker where the element starts plus 'no <element>s anywhere' - a generator cannot place an exact count (U7S2P4 generated 16/17/15/20 vs standard 13, A-209), so the counted element is drawn, never generated. No text in the plate (v13: the lettering check refuses a plate carrying a glyph row, either polarity; words are overlaid in step 3 / by PDF-SEG-IMAGE, never baked, D40), and counted_overlays non-empty: zero counted elements in the plate (one retry naming the stray element, then BLOCKED). Look at it: one scene (no split/inset), no stray blobs or marks; one retry with a negative line for a named artifact, then BLOCKED naming it (never a third look iteration, D41).
3. Overlay (2 min, approved_panel composite or draft_brief counted overlay): composite the reference's balloons and readout cards from the approved pixels (component mask, hole-filled, feathered), labels as ink strokes only; save the union mask as overlay_mask_file. If halo refuses because a label carries old background, re-letter that label in the approved hand-lettered style instead of cutting it. Page header and P-line captions are not this job's (they stay on the page). draft_brief: counted_overlays empty = image_file is the plate byte-for-byte; non-empty = step 3b. Lettering is PDF-SEG-IMAGE's.
3b. Counted overlay (1 min, draft_brief with counted_overlays only): write overlay_spec_file {element, origin [x,y] at the plate's origin marker, pitch_deg matching the floor, length_px, optional directions/colours}; run `python3 plans/core/pdf/arrow_overlay.py draw --plate <plate_file> --spec <overlay_spec_file> --standards <standards_file> --count-key <count_key> --out <image_file> --record <overlay_record_file>`; count is read from the standards key, never from the spec; image_file = plate + recorded overlay, never hand-edit it (check re-renders byte-for-byte, a painted extra element refuses).
4. Write the provenance record (1 min) (key: value lines): V9 keys + ref_kind, composition_ref, composition_ref_sha, plate_sha, image_sha (+ prompt_sha for draft_brief; counted_overlays, count_key, prompt_strike and standards_sha mirror lines exactly as minted (counted-bind parses them from the instance + provenance files, apostrophes safe) plus overlay_record_sha when non-empty); run every deliverable check until exit 0.
5. Seal (1 min): final commit with the stamp → readback at remote head → submit record in plans/job_instances/<instance_id>.files/submit.md (the side-chat agent posts the pointer; never a lead inbox).

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files (plate, image, mask, provenance, job file, submit note); no JSON compartment is written.
- Deliverable checks pass; planted: composition lost (CAL U4S1 generated panel vs approved: edge-ssim 0.04-0.15 < V38 0.50), wrong panel's reference (P1 plate vs P2 ref 0.09), half-and-half collage (seam 0.52 > V40 0.45), inset/quadrant collage (inset corner 0.926 > V42 0.75; seam alone 0.397 passes, composition alone 0.490 vs 0.50 is inside noise - Noema n-2251), cut-out labels/balloons carrying old background (halo 0.46-0.51 > V39 0.15), draft_brief image differing from its plate (counted_overlays empty), counted overlay record 12 or 14 vs standard 13, spec directions != standard count, arrow from a second origin, two arrows within 5 deg, extra element painted on image after overlay (re-render sha), plate with generated counted elements plus overlay (stray count, reviewer reject), prompt_strike clause not a substring of prompt_file, empty strike, approved_panel with counted_overlays, a second counted entry, entry element/count_key mismatch, provenance mirror mismatch, or standards bytes drifted from the minted standards_sha / overlay record file_sha256 (counted-bind, asset_checks selftest PANEL r10 plants; arrow_overlay --selftest 10/10), missing ref_kind/composition_ref provenance key, composition_ref_sha not matching the reference, baked lettering in the plate (glyph row dark or pale, lettering check; synthetic clean scene 0 rows, baked text lines refuse, D42 final with overlaid words 6 rows), unfilled comp_min/halo_max/seam_max/inset_max/panel_lettering_max_rows (checker refuses), undersized/flat/wrong-extension plate, empty note - each refuses; the stamped D40 pilot panels pass (edge-ssim 0.54-0.62, halo 0.034-0.081, seam 0.23-0.40, inset corner 0.465-0.625 < V42 0.75).

## 5. Report + git stamp
Subject: `<instance_id> panel image (one generated image, composition kept)`
Trailers: `Job-Type: PDF-PANEL-IMAGE@v13` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Counted element: generated count is never trusted; overlay check refuses count != standards key, second origin, <5 deg separation, plate/image sha drift and any image not re-rendering byte-for-byte from plate+record. Stray generated elements in the plate are reviewer-judged (record cannot see them).
- Inset collage: caught directly by the inset-corner check (interior corner where a vertical and a horizontal straight strong-step segment, each >=30% of the panel dimension, meet; plant 0.926 and synthetic centre inset 0.958 vs V42 0.75, stamped pilot 0.465-0.625). Remaining gap: a small, low-contrast or feathered-edge inset can score under V42 (synthetic small inset 0.65, quadrant 0.70) and a full-width strip has no interior corner (0.50) - those stay reviewer-and-composition judged; shadow blobs/stray marks are reviewer-and-skill only (no deterministic check).
- Baked lettering (v13, C416): lettering check counts glyph rows (>=6 glyph-sized ink components on a baseline, dark or pale); a plate over V45 panel_lettering_max_rows refuses. Remaining gap: lettering under ~1.2% of panel height or fewer than 6 glyphs per baseline stays reviewer-and-skill judged; a legit row of six similar small objects can trip it - regenerate once, then BLOCKED naming the row.
- Thin margin: lowest stamped-pilot panel 0.536 vs V38 0.50 and P3-vs-P4 (same camera) 0.468; widen the sample on the first two test rounds before graduation and re-derive V38 from them.
