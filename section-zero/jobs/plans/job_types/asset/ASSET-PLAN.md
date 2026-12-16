---
type_id: ASSET-PLAN
title: "List every asset a stamped unit PDF needs, one row per asset with its producing type"
group: asset
subgroup: plan
version: 18
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["asset", "plan", "pdf-approved"]
ready_when: "the unit's <unit_dir>/STAMPS.md carries a STAMP row (stage 80) or a FINAL row (stage 100) on the unit PDF sha (a FINAL row recorded by an adopted PDF-FINAL100 instance stands for a unit Hadi approved at 100 before the catalog existed) AND the asset registry and unit transcript exist at sha; planning runs in parallel with the 80->99 cleanup"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "unit PDF sha has neither a STAMP nor a FINAL row in <unit_dir>/STAMPS.md; an asset plan for this unit on this PDF sha already exists; unit locked at stage 100 with an asset plan already on its final sha and this is not an A/B instance (v18: a FINAL unit with no plan on its final sha is planned once on that sha, because ASSET-PACK needs a plan whose pdf_sha equals the final PDF sha)"
inputs: ["the unit PDF @sha (stamp-80 or final: the sha a STAMP or FINAL row in <unit_dir>/STAMPS.md names)", "asset registry @sha", "unit transcript/narration (sound cues)", "video + unit standards{}", "re-plan only: prior plan + stamp-80 PDF @sha + final PDF @sha"]
output: "one asset plan JSON file for the unit with header unit/pdf_sha/registry_sha/transcript_sha (each sha 12-64 hex chars, a sha256 prefix of the actual source file bytes; plan_check binds pdf_sha, registry_sha and transcript_sha to the files, never only to mint-supplied expect values): one row per element occurrence the PDF shows or narration needs (repeated identical elements are separate rows each carrying a distinct positive-integer occurrence field (occurrence null counts as no occurrence); downstream dedupes by medium+role), each row = id ([A-Za-z0-9_-]+), medium, role, cite p<page>.<panel> canonical within the PDF bounds in resolve or cue:<beat_id> naming a transcript beat in resolve, exactly one of producer or reuse:<registry id>, depends:<row id> only when the producer is a modifier (BL-MATERIAL, BL-LIGHT-CAMERA, BL-ANIMATE, VID-EDIT, MG-RIG, IMG-EDIT), never on a reuse row; an IMG-EDIT row additionally carries exactly the edit instruction operation (cutout|cleanup|crop), anchor_x/anchor_y (numbers 0..1), sticker (bool, absent = false) and depends naming its source image row, and those four keys on any other producer or a reuse row refuse in plan_check; no AUD-VOICE-TAKE/AUD-WORD-ONSETS row (UNIT-AUDIO-PASS owns voice/onsets, ASSET-PACK refuses them), depends graph acyclic; no extra row keys and no extra header keys, duplicate JSON keys refused at any level in plan and registry; reuse reads the canonical entries registry ASSET-REGISTER writes (assets-shaped registry refused); completeness is reviewer-only"
estimated_minutes: 14
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "plan_check passes with PDF bounds, beat_ids each present as a whole token in the sha-bound transcript file, panels_per_page defined exactly once in the visual group of the required standards file whose visual/audio/structure groups are group shapes (structure-only, banana-group, duplicate or nested definitions refused), equal to the claimed value, executed in the deliverable command (inflated mint bound and missing/unreadable standards file refused), header shas bound to the PDF/registry/transcript file bytes, claimed_head in job-file front matter (body line and blank quoted claimed_by/claimed_at refused) and proved parent/grandparent of the claim commit that introduces it (stale ancestor refused), claimed_by/claimed_at equal to that claim commit values with claimed_at a timezone-aware instant not in the future and not predating the claimed_head commit beyond 120 s skew (post-claim rewrite, claimed_at banana and claimed_at 2020 in the claim commit refused), capitalised (any capitalisation)/indented/heading/bullet/bold/table/blockquote/checkbox/code-span/hyphenated/zero-width bound-key lines in front matter refused, zero-width/link-form rows/result/instance lines in the submit note refused by both parsers, trailing-negated positive result (DONE? no ...) refused by --no-failed, pdf_pages counted from distinct Kids leaves in the PDF page tree (Kids reachable from /Type/Pages cross-checked with /Count; duplicate kid and unresolved kid refused, root /Count never trusted, orphan page object outside Kids not counted, comments/stream content stripped), reuse approved in the canonical entries registry, and the submit note bound with --no-failed; result truth is reviewer-only, not checker-bound; a non-maker (reviewer lane, paid by the review instance, not this job) walks the PDF panel by panel and names any visible element with no plan row (miss = REJECTED)"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "audio", "structure"]
instance_fill: ["scope.unit", "source=[unit PDF @sha, asset registry @sha, unit transcript @sha; re-plan adds prior plan + stamp-80 and final PDF shas]", "target_files=[<asset_plan>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[] may_create_paths=[/assets] (plan JSON newly created; no existing JSON edited)", "resolve={unit_pdf, unit_transcript, asset_registry, asset_plan, lead_inbox, unit, pdf_sha, registry_sha, transcript_sha, pdf_pages=<page count of the unit PDF at pdf_sha, counted at mint; plan_check recounts the PDF bytes and refuses any mismatch>, standards_file=<standards JSON carrying panels_per_page; required, plan_check refuses a missing/unreadable standards file>, panels_per_page=<value read from standards_file; plan_check refuses any mismatch>, beat_ids=<comma-separated transcript beat ids at transcript_sha, or none; plan_check refuses any id absent from the transcript file>, claimed_head=<full 40-hex fresh head sha checked at claim, written by step 2 into job-file front-matter field claimed_head beside non-blank claimed_by/claimed_at (claimed_at a timezone-aware instant) and committed in the claim commit; plan_check refuses a body-line claimed_head, blank claim fields, claimed_by/claimed_at rewritten after that claim commit, a claimed_at that is not a timezone-aware instant not in the future or that predates the claimed_head commit beyond 120 s skew, capitalised/indented/heading/bullet/bold/table/blockquote/checkbox/code-span/hyphenated/zero-width bound-key lines, and any claimed_head that is not parent/grandparent of the claim commit introducing it>}"]
info_flow: "PDF->assets"
compartment: unit
ab_role: variant-scoped
ab_existing: refuse
deliverables: [{"kind": "file", "path": "<asset_plan>", "check": "python3 plans/core/jobs/plan_check.py <asset_plan> <asset_registry> plans/job_types --pdf-pages <pdf_pages> --panels-per-page <panels_per_page> --beat-ids <beat_ids> --pdf-file <unit_pdf> --transcript-file <unit_transcript> --job-file plans/job_instances/<instance_id>.md --claimed-head <claimed_head> --standards-file <standards_file> --expect-unit <unit> --expect-pdf-sha <pdf_sha> --expect-registry-sha <registry_sha> --expect-transcript-sha <transcript_sha> --note plans/hq/<lead_inbox>/<instance_id>-submit.md"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require rows,result --words result:3 --no-failed"}]
hadi_verdict: false
git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default
written_by: Ravi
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

# ASSET-PLAN — List every asset a stamped unit PDF needs, one row per asset with its producing type

## 1. Start
The plan is a list, never production. It may start at stamp 80; when PDF-FINAL100 lands a new sha, re-run on the final sha and re-plan only the panels pdf_checks changes names (re-source, not redo). Reuse beats new: an approved registered asset that fits the role is named reuse, not re-made. Background is a scene element; the void is its invisible state and needs no asset. Claim records the checked fresh head in the job-file front-matter field claimed_head, beside claimed_by/claimed_at.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the stamped PDF at the source sha, panel by panel, with its visual narration lines
2. the unit transcript (sound cues)
3. the asset registry in canonical entries shape (approved assets and their roles)
4. plans/job_types/asset/ (which type produces which medium)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write claimed_head (the fresh head checked at claim) into the job file beside claimed_by/claimed_at (claimed_at timezone-aware, e.g. 2026-12-15T10:00:00-05:00; the claim commit freezes all three, later rewrites refuse); record the PDF/registry/transcript sha256 prefixes (12-64 hex each, of the actual files) in the plan header (1 min).
3. Walk every panel; write one row per visible element and per sound cue, with cite inside the resolve PDF bounds / beat ids. Background/void rows follow standard V6; sound-cue rows follow A3. Repeated identical elements get separate rows each with a distinct positive-integer occurrence (null counts as none) (dedupe downstream by medium+role); modifier producers name depends:<source row>, acyclic; an IMG-EDIT row names its source image row in depends and carries operation (cutout|cleanup|crop), anchor_x/anchor_y (0..1) and sticker (bool, absent = false) — the edit instruction lives in the row, never in mint prose (6 min).
4. Match each row against the canonical entries registry: reuse only an approved entry whose medium and role fit; otherwise name the producing type (3 min).
5. Run plan_check with the PDF/transcript files, job file and claimed_head, expected header, bounds, beat ids, the required standards file and submit note (note rows line exactly `rows: <count>`); hand to the lead (2 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- header names unit, pdf_sha, registry_sha, transcript_sha (12-64 hex each, bound by plan_check to the source file bytes); front-matter claimed_head equal to resolve claimed_head (full 40-hex), non-blank claimed_by/claimed_at equal to the claim-commit values, claimed_at a timezone-aware instant not in the future and not predating the claimed_head commit beyond 120 s skew, proved by plan_check parent/grandparent of the claim commit introducing it (fake sha, stale ancestor, body-line claimed_head, post-claim claim-field rewrite, claimed_at banana/2020 and capitalised/indented/heading/bullet/bold/table/blockquote/checkbox/code-span/hyphenated/zero-width bound-key lines, zero-width/link-form submit-note rows/result/instance lines and trailing-negated positive result refused); pdf_pages equals the distinct-Kids-leaf page-tree count plan_check walks cross-checked with /Count (duplicate/unresolved kid, orphan page object and inflated mint count refused); every beat_id present in the transcript file, panels_per_page defined exactly once in the visual group of a standards file whose visual/audio/structure groups are group shapes, equal to the claimed value (missing standards file refused), no extra header keys and no duplicate JSON keys in plan or registry
- every panel element and sound cue has a row; repeated identical elements each carry a distinct positive-integer occurrence (null counts as none); no AUD-VOICE-TAKE/AUD-WORD-ONSETS producer row
- ids unique; depends graph acyclic
- every row: valid medium, cite exists within PDF bounds / transcript beats, producer XOR approved reuse in the canonical entries registry (assets-shaped registry refused); an IMG-EDIT row is a modifier row (depends = source image row) carrying operation cutout|cleanup|crop, anchor_x/anchor_y numbers 0..1, sticker bool or absent, and no other row carries those keys

## 5. Report + git stamp
Subject: `<instance_id> asset plan written`
Trailers: `Job-Type: ASSET-PLAN@v18` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A PDF panel is ambiguous about what is shown: HELD on PDF-APPLY for that panel, never guess the asset.
