---
type_id: PDF-PANEL-IMAGE
title: "One generated panel image, composition kept"
group: pdf
subgroup: production
version: 15
style_examples: true  # C164/D32: inj_style approved+contrast+bad examples at pickup, style_sha pinned at claim
status: draft-for-review
graduated_version: 13
graduated_at: "2026-12-19T13:01:48+00:00"
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
side_chats: ["builder", "reviewer"]
filter_tags: ["pdf", "forward", "transcript-or-pdf-ready"]
ready_when: "counted_overlays (v15 multi-rig, A-1527/A-1528/A-1531/A-1535: one entry draws the standard count PER RIG via arrow_overlay spec rigs[] -- a brief naming several thirteen-arrow rigs is counted, never counted-empty expecting the generator to count, and counted-empty mints list no overlay-spec/record in target_files/may_create_paths; mint/audit gate C75 flags both flaws; v11, A-209; r10 owner fix): mint fills counted_overlays=[{element,count_key}] with EXACTLY ONE entry, draft_brief only (approved_panel always []), when the brief/prompt names an element whose count is a standards key (today arrow -> rig_arrow_count, V25), else []; the entry count_key must equal the count_key fill; non-empty requires injected standards carrying that count_key, standards_file plus standards_sha (sha256 of its bytes) pinned at mint, plans/core/pdf/arrow_overlay.py present, prompt_strike clauses that are exact substrings of prompt_file, and overlay_spec_file/overlay_record_file paths minted; empty = v9 behaviour unchanged. ref_kind approved_panel: the approved unit PDF at a sha whose bytes hash-match that unit's STAMPS.md, page+panel box named at mint; ref_kind draft_brief: depends_on PDF-SEG-DRAFT instance DONE at sha whose panels[] record for panel_id names brief_file and prompt_file. Both: injected visual standards carry V8 image_min_px, V9 image_provenance_keys, V10 image_min_std, V38 panel_comp_min, V39 overlay_halo_max, V40 panel_seam_max, V42 panel_inset_max, V45 panel_lettering_max_rows and the unit's style_category (missing any = STOP at mint)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, approved PDF bytes not hash-matching STAMPS"
inputs: ["ref_kind approved_panel: approved unit PDF page crop (panel interior) at a STAMPS-matched sha = composition_ref and overlay_source", "ref_kind draft_brief: PDF-SEG-DRAFT instance DONE at sha, its panels[] record for panel_id, brief_file + prompt_file", "injected style_category pair anchors (WORKSHOP / COMPUTER SPACE approved panels) and the PDF-PANEL-IMAGE skill with its D42 good/bad examples"]
output: "plate_file: ONE generated image per panel, no lettering, composition from composition_ref (camera, framing, objects, free text zones); image_file: approved_panel = plate + the reference's in-panel overlays (balloons, readout cards, labels) composited from the approved pixels with no carried-over background; draft_brief = the plate itself when counted_overlays is empty, else plate + the recorded counted overlay drawn by arrow_overlay.py (image_file never hand-edited; lettering stays PDF-SEG-IMAGE's). Provenance record: V9 keys + ref_kind, composition_ref, composition_ref_sha, prompt_sha, plate_sha, image_sha. PDF-layer gate (Hadi D41 2026-12-16 16:46): composition kept + text legible; no look score"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "non-maker reruns the deliverable checks, then looks at plate and image beside composition_ref on two axes only (D41): COMPOSITION kept (camera, framing, every object, free text zones) and TEXT legible at phone size; forbidden traits from the skill (pasted-collage/flat lighting, shadow blobs or stray marks, cut-out halos, collage split) are a reject with the panel and the trait named; never a look score, never 'make it prettier' (fine look is the asset layer's, D41); sample 5 provenance claims, pass only if <=1/5 wrong; counted element (v11) is never counted by eye: rerun arrow_overlay check, look only for stray counted elements left in the plate, origin marker(s) vs rig arrow origin agreement (one marker per rig, multi-rig v15), and overlay reading as part of the scene at phone size (D41, no look score)"
film_or_system: film
skills_to_load: ["PDF-PANEL-IMAGE"]
standards_groups: ["transcript", "visual"]
instance_fill: ["objective", "source", "scope", "target_files", "target_paths", "ref_kind", "composition_ref", "composition_ref_sha", "overlay_mask_file", "plate_file", "image_file", "provenance_file", "draft_file", "prompt_file", "brief_file", "panel_id", "width", "height", "std_min", "comp_min", "halo_max", "seam_max", "inset_max", "panel_lettering_max_rows", "style_category", "lead_inbox", "counted_overlays", "count_key", "prompt_strike", "overlay_spec_file", "overlay_record_file", "standards_file", "standards_sha"]
info_flow: "transcript->PDF"
compartment: segment
ab_role: none
ab_existing: refuse
deliverables: [{"kind": "image", "path": "<plate_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <plate_file> --min-w <width> --min-h <height> && python3 plans/core/jobs/asset_checks.py content <plate_file> --min-std <std_min> && python3 plans/core/jobs/asset_checks.py still-ext <plate_file> && python3 plans/core/jobs/pdf_panel_checks.py single <plate_file> --max-seam <seam_max> --max-inset <inset_max> && python3 plans/core/jobs/pdf_panel_checks.py lettering <plate_file> --max-rows <panel_lettering_max_rows>"}, {"kind": "composition", "path": "<plate_file>", "check": "test <ref_kind> != approved_panel || python3 plans/core/jobs/pdf_panel_checks.py comp <plate_file> <composition_ref> --min <comp_min>"}, {"kind": "overlay", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <image_file> --min-w <width> --min-h <height> && ( test <ref_kind> = approved_panel && python3 plans/core/jobs/pdf_panel_checks.py halo <image_file> <plate_file> <composition_ref> --masks <overlay_mask_file> --max <halo_max> || ( test <ref_kind> = draft_brief -a \"<counted_overlays>\" = \"[]\" -a \"$(sha256sum < <image_file>)\" = \"$(sha256sum < <plate_file>)\" ) || ( test <ref_kind> = draft_brief -a \"<counted_overlays>\" != \"[]\" && python3 plans/core/pdf/arrow_overlay.py check --record <overlay_record_file> --image <image_file> --plate <plate_file> --standards <standards_file> --count-key <count_key> ) )"}, {"kind": "provenance", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py provenance <provenance_file> --require prompt,model,seed_or_id,plan_row,cite,ref_kind,composition_ref && python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> composition_ref_sha <composition_ref> && python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> plate_sha <plate_file> && python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> image_sha <image_file> && ( test <ref_kind> = approved_panel || python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> prompt_sha <prompt_file> ) && ( test \"<counted_overlays>\" = \"[]\" || python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> overlay_record_sha <overlay_record_file> ) && python3 plans/core/jobs/asset_checks.py counted-bind plans/job_instances/<instance_id>.md <provenance_file> --standards \"<standards_file>\" --overlay-record \"<overlay_record_file>\""}, {"kind": "hq_note", "path": "plans/job_instances/<instance_id>.files/submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/job_instances/<instance_id>.files/submit.md --instance <instance_id> --keys result"}]
hadi_verdict: false
git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default
written_by: Noema
drafted_by: "Ravi v15 multi-rig counted overlay + C75 mint gate (A-1527/A-1528/A-1531/A-1535, R56/R57 BLOCKED counted-empty thirteen-arrow briefs); Ravi v13 baked-lettering gate (deviation C416: pdf_panel_checks lettering mode + V45 panel_lettering_max_rows, plants clean 0 rows / baked dark+pale refuse; Noema v11 counted-bind owner fix, v10 counted-overlay render A-209, v9 D41/D42 draft by Ravi)"
reviewed_by: ""
# ----- instance fields (empty in the type) -----
instance_id: ""
type_version: ""
lifecycle: ""
held_on: ""
objective: ""
source: []
scope: {video: "", unit: "", segment: "", scene: "", beat: ""}
target_files: []
target_paths: []
may_create_paths: []
depends_on_instances: []
parent_instance: ""
redo_of: ""
deadline: ""
claimed_by: ""
claimed_at: ""
maker_run: ""
held_since: ""
held_minutes: 0
done_at: ""
own_minutes: ""
attempts: 0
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
