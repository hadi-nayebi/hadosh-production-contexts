---
type_id: ASSET-PLAN
title: List every asset a stamped unit PDF needs, one row per asset with its producing type
group: asset
subgroup: plan
version: 21
status: draft-for-review
graduated_version: 20
graduated_at: '2026-12-17T01:08:14+00:00'
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats:
- builder
filter_tags:
- asset
- plan
- pdf-approved
ready_when: the unit's <unit_dir>/STAMPS.md carries a STAMP row (stage 80) or a FINAL row (stage 100) on the unit PDF sha (a FINAL row recorded by an adopted PDF-FINAL100 instance stands for a unit Hadi
  approved at 100 before the catalog existed) AND the asset registry and unit transcript exist at sha; planning runs in parallel with the 80->99 cleanup
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: 'unit PDF sha has neither a STAMP nor a FINAL row in <unit_dir>/STAMPS.md; an asset plan for this unit on this PDF sha already exists; unit locked at stage 100 with an asset plan already
  on its final sha and this is not an A/B instance (v18: a FINAL unit with no plan on its final sha is planned once on that sha, because ASSET-PACK needs a plan whose pdf_sha equals the final PDF sha)'
inputs:
- 'the unit PDF @sha (stamp-80 or final: the sha a STAMP or FINAL row in <unit_dir>/STAMPS.md names)'
- asset registry @sha
- unit transcript/narration (sound cues)
- video + unit standards{}
- 're-plan only: prior plan + stamp-80 PDF @sha + final PDF @sha'
output: 'one asset plan JSON file for the unit with header unit/pdf_sha/registry_sha/transcript_sha (each sha 12-64 hex chars, a sha256 prefix of the actual source file bytes; plan_check binds pdf_sha,
  registry_sha and transcript_sha to the files, never only to mint-supplied expect values): one row per unique asset (medium+role unique; v20 row-shape unique, plan_check --row-shape unique refuses a second
  medium+role row and any occurrence field — the v19 per-occurrence prose diverged 61 vs 556 rows on the same input, r-1081), header also carries panels_walked (every panel in bounds exactly once) and empty_panels
  [{panel, reason}] with reason in {score-page, appendix, repeat, blank} (closed enum, n-2196); an empty panel is exactly a walked panel no asset row cites — the empty count is len(empty_panels), never
  a separately counted number; a walked panel no row cites and not declared empty, and a declared-empty panel a row cites, both refuse; each row = id ([A-Za-z0-9_-]+), medium in the closed enum {audio,
  image, video, blender, motion, data} (exactly plan_check MEDIA; off-enum refused; a still 3D object is blender, a rendered clip is video, a label/diagram overlay is motion, a flat picture is image — never
  invent a medium), role a canonical slug ^[a-z0-9]+(-[a-z0-9]+)*$ naming the asset function only (no spaces, case or panel/page reference; location lives in cite; the same element keeps the same role in
  every panel, so medium+role is the row identity), flag_reason in {consistency, motion, background-once} on every row (D40, --require-flag-reason), cite = list of every occurrence cite, each p<page>.<panel>
  canonical within the PDF bounds in resolve or cue:<beat_id> naming a transcript beat in resolve, exactly one of producer or reuse:<registry id>, depends:<row id> only when the producer is a modifier (BL-MATERIAL,
  BL-LIGHT-CAMERA, BL-ANIMATE, VID-EDIT, MG-RIG, IMG-EDIT), never on a reuse row; an IMG-EDIT row additionally carries exactly the edit instruction operation (cutout|cleanup|crop), anchor_x/anchor_y (numbers
  0..1), sticker (bool, absent = false) and depends naming its source image row, and those four keys on any other producer or a reuse row refuse in plan_check; no AUD-VOICE-TAKE/AUD-WORD-ONSETS row (UNIT-AUDIO-PASS
  owns voice/onsets, ASSET-PACK refuses them), depends graph acyclic; no extra row keys and no extra header keys, duplicate JSON keys refused at any level in plan and registry; reuse reads the canonical
  entries registry ASSET-REGISTER writes (assets-shaped registry refused); completeness is reviewer-only'
estimated_minutes: 14
size_bucket: 20
kill_at_minutes: 40
reviewer: non-maker
review_method: plan_check passes with PDF bounds, beat_ids each present as a whole token in the sha-bound transcript file, panels_per_page defined exactly once in the visual group of the required standards
  file whose visual/audio/structure groups are group shapes (structure-only, banana-group, duplicate or nested definitions refused), equal to the claimed value, executed in the deliverable command (inflated
  mint bound and missing/unreadable standards file refused), header shas bound to the PDF/registry/transcript file bytes, claimed_head in job-file front matter (body line and blank quoted claimed_by/claimed_at
  refused) and proved parent/grandparent of the claim commit that introduces it (stale ancestor refused), claimed_by/claimed_at equal to that claim commit values with claimed_at a timezone-aware instant
  not in the future and not predating the claimed_head commit beyond 120 s skew (post-claim rewrite, claimed_at banana and claimed_at 2020 in the claim commit refused), capitalised (any capitalisation)/indented/heading/bullet/bold/table/blockquote/checkbox/code-span/hyphenated/zero-width
  bound-key lines in front matter refused, zero-width/link-form rows/result/instance lines in the submit note refused by both parsers, trailing-negated positive result (DONE? no ...) refused by --no-failed,
  pdf_pages counted from distinct Kids leaves in the PDF page tree (Kids reachable from /Type/Pages cross-checked with /Count; duplicate kid and unresolved kid refused, root /Count never trusted, orphan
  page object outside Kids not counted, comments/stream content stripped), reuse approved in the canonical entries registry, and the submit note bound with --no-failed; result truth is reviewer-only, not
  checker-bound; a non-maker (reviewer lane, paid by the review instance, not this job) walks the PDF panel by panel and names any visible element with no plan row (miss = REJECTED)
film_or_system: film
skills_to_load: []
standards_groups:
- visual
- audio
- structure
instance_fill:
- objective
- source
- scope
- target_files
- target_paths
- may_create_paths
- unit_pdf
- unit_transcript
- asset_registry
- asset_plan
- lead_inbox
- unit
- pdf_sha
- registry_sha
- transcript_sha
- pdf_pages
- standards_file
- panels_per_page
- beat_ids
info_flow: PDF->assets
compartment: unit
ab_role: variant-scoped
ab_existing: refuse
deliverables:
- kind: file
  path: plans/job_instances/ASSET-PLAN-U6-noema-R22/asset_plan.json
  check: python3 plans/core/jobs/plan_check.py plans/job_instances/ASSET-PLAN-U6-noema-R22/asset_plan.json plans/context/assets/registry.json plans/job_types --pdf-pages 18 --panels-per-page 4 --beat-ids
    B057,B058,B059,B059.1,B060,B061,B062,B063,B064,B065 --pdf-file plans/context/units/unit-06/unit-06-ravi-v16.pdf --transcript-file plans/context/units/unit-06/TRANSCRIPT_LOCKED.md --job-file plans/job_instances/ASSET-PLAN-U6-noema-R22.md
    --claimed-head job --standards-file plans/context/STANDARDS.draft.json --expect-unit unit-06 --expect-pdf-sha c7d725b74b41d4bb --expect-registry-sha 6e01ff060c03f745 --expect-transcript-sha 5783715db4133508
    --row-shape unique --require-flag-reason --note plans/job_instances/ASSET-PLAN-U6-noema-R22.files/submit.md
- kind: hq_note
  path: plans/job_instances/ASSET-PLAN-U6-noema-R22.files/submit.md
  check: python3 plans/core/jobs/asset_checks.py note plans/job_instances/ASSET-PLAN-U6-noema-R22.files/submit.md --instance ASSET-PLAN-U6-noema-R22 --require rows,result --words result:3 --no-failed
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: ASSET-PLAN-U6-noema-R22
type_version: 21
lifecycle: INVALIDATED
held_on: ASSET-PLAN not graduated at the pinned/current version (pin v21, type current v21, star ledger graduated v20; post-graduation bump unproven) — held until the pinned version is proven or reminted
  at the graduated version (TLDR-0022a)
objective: 'ASSET-PLAN v21 test round R22 (lane B copy, noema-labelled): list every asset the FINAL unit-06 PDF plans/context/units/unit-06/unit-06-ravi-v16.pdf needs, one row per unique asset, cite every
  occurrence, panels_walked + empty_panels closed; same pinned input both copies, Ravi lane B (Reviews/TestB) runs this copy; a v21 pair DONE + cross-review pass proves v21 and releases HELD U6/U7/U8 production
  plans; test output never accepted into production'
source:
- path: plans/context/units/unit-06/unit-06-ravi-v16.pdf
  sha: 49c5a87606f306df931e97a4630d12494b54a75f
- path: plans/context/assets/registry.json
  sha: 035ebf87f7d4b47df299019b883b6be25e5566aa
- path: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
  sha: 63f7522fd7cef2b69067ade0ec4d5b542379b90c
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-06
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/ASSET-PLAN-U6-noema-R22/asset_plan.json
- plans/job_instances/ASSET-PLAN-U6-noema-R22.md
- plans/job_instances/ASSET-PLAN-U6-noema-R22.files/submit.md
target_paths: []
may_create_paths:
- /unit
- /pdf_sha
- /registry_sha
- /transcript_sha
- /assets
- /panels_walked
- /empty_panels
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
maker_run: ''
held_since: '2026-12-20T03:31:32+00:00'
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
unit_pdf: plans/context/units/unit-06/unit-06-ravi-v16.pdf
unit_transcript: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
asset_registry: plans/context/assets/registry.json
unit: unit-06
pdf_sha: c7d725b74b41d4bb
registry_sha: 6e01ff060c03f745
transcript_sha: 5783715db4133508
pdf_pages: 18
standards_file: plans/context/STANDARDS.draft.json
panels_per_page: 4
beat_ids: B057,B058,B059,B059.1,B060,B061,B062,B063,B064,B065
asset_plan: plans/job_instances/ASSET-PLAN-U6-noema-R22/asset_plan.json
lead_inbox: inbox_noema
side: noema
run_kind: test
priority: 2
release_when: ''
flaw_checks: []
flaw_condition: none-recorded
skill_path: plans/job_types/_skills/ASSET-PLAN.skill.md
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
input_sha: 1f945d9913cf421f5098aa4ec33819d67a1d3f08
skill_sha: d2f94bff96d89d6e0bfa999a85bcf3da4c0a5988492b9ca7e5a9559716d675dd
critique:
- pass: 1
  by: Production
  at: '2026-12-20T03:41:31+00:00'
  verdict: flagged
  note: 'Production 2238 pass1: audit p0 C54 transcript None/transcript_sha 5783715db4133508 not whole embedded resolve-pin pair (fill is unit_transcript, no transcript field) + C66 paired ravi-R22 objective
    diverges (lane A vs lane B copy wording, same contract otherwise); 4/4 source pins match both copies, type v21 current graduated v20, HELD exact on unproven v21, priority2, deps none, pdf_sha c7d725b7
    FINAL; fix mint fill transcript resolve-pin + identical objective both copies (batch flaw both copies) before release, never clean'
  side: ravi
- pass: 2
  by: Context
  at: '2026-12-20T03:46:34+00:00'
  verdict: flagged
  note: 'Context 2243 pass2 fallback: audit HELD p1 C54 transcript None/transcript_sha 5783715db4133508 not whole embedded resolve-pin pair (fill unit_transcript, no transcript field) + C66 paired ravi-R22
    objective diverges lane A/B wording; read round: objective FINAL unit-06 v16 asset list teaches v21 row-shape, sources 4/4 pins match git hash-object, deps none, HELD exact pin v21 vs graduated v20,
    target asset_plan+submit; cannot approve clean until mint fixes transcript resolve-pin fill + identical objective both copies (batch flaw, delete+remint or mint-owner fix, never hand-edit)'
  side: ravi
  pass2_by_fallback: true
minted_by: ravi
held_count: 1
history:
- 2026-12-20T03:31:32+00:00 PLANNED->HELD minted
- '2026-12-20T03:48:54+00:00 HELD->INVALIDATED batch flaw delete whole: mint_critique C54 transcript pin pair missing (unit_transcript only) + C66 pair objectives diverge (lane A/B wording) + test round
  wrongly HELD on unproven v21 (the pair is how v21 gets proven); remint R23 identical objective, transcript resolve-pin, no hold, under scope-lifted C8 for final unit-06'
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
3. Walk every panel and record panels_walked (every panel in bounds) plus empty_panels with a closed-enum reason for each panel with no asset; write one row per unique asset (medium+role; medium from the closed enum {audio, image, video, blender, motion, data}, role a lowercase hyphenated function slug with no panel reference, flag_reason consistency|motion|background-once on every row), its cite list naming every panel/beat occurrence; empty = walked panel no row cites, count = len(empty_panels). Background/void rows follow standard V6; sound-cue rows follow A3. Never a second row for a repeat and never an occurrence field (v20); modifier producers name depends:<source row>, acyclic; an IMG-EDIT row names its source image row in depends and carries operation (cutout|cleanup|crop), anchor_x/anchor_y (0..1) and sticker (bool, absent = false) — the edit instruction lives in the row, never in mint prose (6 min).
4. Match each row against the canonical entries registry: reuse only an approved entry whose medium and role fit; otherwise name the producing type (3 min).
5. Run plan_check --require-flag-reason with the PDF/transcript files, job file and claimed_head, expected header, bounds, beat ids, the required standards file and submit note (note rows line exactly `rows: <count>`); hand to the lead (2 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- header names unit, pdf_sha, registry_sha, transcript_sha (12-64 hex each, bound by plan_check to the source file bytes); front-matter claimed_head equal to resolve claimed_head (full 40-hex), non-blank claimed_by/claimed_at equal to the claim-commit values, claimed_at a timezone-aware instant not in the future and not predating the claimed_head commit beyond 120 s skew, proved by plan_check parent/grandparent of the claim commit introducing it (fake sha, stale ancestor, body-line claimed_head, post-claim claim-field rewrite, claimed_at banana/2020 and capitalised/indented/heading/bullet/bold/table/blockquote/checkbox/code-span/hyphenated/zero-width bound-key lines, zero-width/link-form submit-note rows/result/instance lines and trailing-negated positive result refused); pdf_pages equals the distinct-Kids-leaf page-tree count plan_check walks cross-checked with /Count (duplicate/unresolved kid, orphan page object and inflated mint count refused); every beat_id present in the transcript file, panels_per_page defined exactly once in the visual group of a standards file whose visual/audio/structure groups are group shapes, equal to the claimed value (missing standards file refused), no extra header keys and no duplicate JSON keys in plan or registry
- every panel element and sound cue is covered by exactly one unique-asset row (medium+role unique, cite list = every occurrence, occurrence field refused); panels_walked covers every panel in bounds exactly once, empty_panels reasons in {score-page, appendix, repeat, blank}, no walked panel uncited-undeclared and no declared-empty panel cited; no AUD-VOICE-TAKE/AUD-WORD-ONSETS producer row
- ids unique; depends graph acyclic
- every row: medium in {audio, image, video, blender, motion, data}, role a canonical slug, flag_reason in {consistency, motion, background-once}, cite exists within PDF bounds / transcript beats, producer XOR approved reuse in the canonical entries registry (assets-shaped registry refused); an IMG-EDIT row is a modifier row (depends = source image row) carrying operation cutout|cleanup|crop, anchor_x/anchor_y numbers 0..1, sticker bool or absent, and no other row carries those keys

## 5. Report + git stamp
Subject: `<instance_id> asset plan written`
Trailers: `Job-Type: ASSET-PLAN@v21` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A PDF panel is ambiguous about what is shown: HELD on PDF-APPLY for that panel, never guess the asset.
- v19 (MAIN-1219, Hadi 12:13/12:19 slot fill): instance_fill is plain field names (the r-1025 mint gate reads each declared entry as a key, so the v18 prose entries made the type unmintable); the claim head is unknown at mint, so the check passes `--claimed-head job` and plan_check reads the single front-matter claimed_head and keeps every claim-commit binding (selftest 140/140); pdf_sha/registry_sha/transcript_sha are minted as 16-hex sha256 prefixes (12-64 allowed); default_lane builder so a side-chat lane pair can run it (D19 real path), the non-maker completeness walk stays reviewer work.
- v20 (watchdog1313, r-1081): row granularity pinned unique-asset with cite list + panels_walked/empty_panels closed enum, enforced by plan_check --row-shape unique (selftest 154/154, 8 new plants incl. the 61-vs-556 second-row shape and free-text empty reason); legacy occurrence shape remains the plan_check default so v19 instances recheck verbatim. Next rounds mint at v20 both sides; v19 submitted rounds keep their verdicts as divergence evidence, not countable agreement.
- v21 (tldr1719, Noema n-2245 owner-major L4xI4=16, run_evidence: same pinned input pdf_sha b07e4a918420 produced 65/42/52/57 rows with disjoint medium vocabularies): medium closed enum named in the type (it lived only in plan_check MEDIA, so workers guessed subsets), role canonical slug enforced in plan_check unique shape (selftest 159/159, plants: case/space/panel-ref role refused, hyphenated slug accepted), empty panel defined as walked-and-uncited with count=len(empty_panels), flag_reason required via --require-flag-reason (D40 flip planned for v21). Next pair reruns both sides at v21 on the same pins; v20 submitted rounds are divergence evidence, not countable agreement.
