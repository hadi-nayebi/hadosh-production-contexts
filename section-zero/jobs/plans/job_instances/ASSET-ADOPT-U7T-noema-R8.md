---
type_id: ASSET-ADOPT
title: Adopt a pre-existing live asset into the registry
group: asset
subgroup: readiness
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
role: storyboard-pdf
default_lane: builder
side_chats:
- builder
- reviewer
filter_tags:
- asset
- execute
- transcript-or-pdf-ready
ready_when: 'asset file already live at asset_path with named evidence of prior approval/use at sha; registry file present at sha; no registry entry with id plan_row or asset_path yet; test rounds: registry_file
  is the per-side registry-test-<side>.json copy, production: canonical registry only'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: held_on input missing, frozen span, entry id or asset_path already registered, maker would review own work
inputs:
- asset file at asset_path (pre-existing, no producer child)
- evidence file at evidence_path + evidence_sha proving prior approval/use
- registry at sha
- plan_row, medium, role, unit, pdf_sha from mint
output: one registry entry {id=plan_row, status:registered, origin:adopted, medium, role, unit, pdf_sha, asset_path, asset_sha256, evidence_path, evidence_sha, provenance, measured} appended once; sha256(asset_path)
  recomputed receiver-side; placement/look fields never in registry; adoption never approves (ASSET-PACK-REVIEW approves)
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: non-maker reruns the deliverable checks, recomputes sha256(asset_path) and evidence_sha, samples 5 claims from the report; pass only if <=1/5 wrong, with evidence
film_or_system: film
skills_to_load: []
standards_groups:
- visual
instance_fill:
- objective
- source
- scope
- target_files
- target_paths
- may_create_paths
- registry_file
- plan_row
- medium
- role
- unit
- pdf_sha
- pdf_path
- asset_path
- evidence_path
- evidence_sha
- image_min_px
- lead_inbox
- instance_id
info_flow: PDF->assets
compartment: unit
ab_role: none
ab_existing: refuse
deliverables:
- kind: registry_entry
  path: plans/context/assets/registry-test-noema.json
  check: jq -e --arg id ADOPT-U7-STORYBOARD-V7-PDF --arg unit unit-07 --arg pdf 2745c88571fc2e83dd31801928e69b1dfc1368366f49b7ce6221535bb5c7c8e6 --arg path plans/context/units/unit-07/unit-07-storyboard-v7.pdf
    --arg ev plans/context/units/unit-07/REF.md --arg evsha 299ebea7d7e4a86a61cb0db002cd9c5bf91f7363f2da23f43a7e6b513b11a55e --arg medium pdf --arg role storyboard-pdf --argjson minpx '[1920,1080]' '[.entries[]|select(.id==$id)]
    as $e | ($e|length)==1 and ([.entries[]|select(.asset_path==$path)]|length)==1 and $e[0].status=="registered" and $e[0].origin=="adopted" and $e[0].unit==$unit and $e[0].pdf_sha==$pdf and $e[0].asset_path==$path
    and $e[0].evidence_path==$ev and $e[0].evidence_sha==$evsha and $e[0].medium==$medium and $e[0].role==$role and ($e[0].asset_sha256|test("^[0-9a-f]{64}$")) and ($e[0].provenance|type=="object" and (.adopted_from|type=="string"
    and length>0) and (.prior_use|type=="string" and length>0)) and ($e[0].measured|type=="object" and length>0) and (($e[0].medium!="pdf") or (($e[0].measured|keys)==["bytes","pages"] and ($e[0].measured.pages|type=="number"
    and .>0 and .==floor) and ($e[0].measured.bytes|type=="number" and .>0 and .==floor))) and (($e[0].medium!="image") or (($e[0].measured|keys)==["height","width"])) and (($e[0].medium!="image") or ($e[0].measured.width>=$minpx
    and $e[0].measured.height>=$minpx)) and ($e[0]|keys)==["asset_path","asset_sha256","evidence_path","evidence_sha","id","measured","medium","origin","pdf_sha","provenance","role","status","unit"]' plans/context/assets/registry-test-noema.json
    && test "$(sha256sum plans/context/units/unit-07/unit-07-storyboard-v7.pdf | cut -d' ' -f1)" = "$(jq -r --arg id ADOPT-U7-STORYBOARD-V7-PDF '.entries[]|select(.id==$id)|.asset_sha256' plans/context/assets/registry-test-noema.json)"
    && grep -Fq plans/context/units/unit-07/unit-07-storyboard-v7.pdf plans/context/units/unit-07/REF.md && test "$(sha256sum plans/context/units/unit-07/REF.md | cut -d' ' -f1)" = "299ebea7d7e4a86a61cb0db002cd9c5bf91f7363f2da23f43a7e6b513b11a55e"
    && test "$(sha256sum plans/context/units/unit-07/unit-07-storyboard-v7.pdf | cut -d' ' -f1)" = "2745c88571fc2e83dd31801928e69b1dfc1368366f49b7ce6221535bb5c7c8e6" && { test "pdf" != image || python3
    plans/core/jobs/asset_checks.py dims plans/context/units/unit-07/unit-07-storyboard-v7.pdf --exact --min-w "$(jq -r --arg id ADOPT-U7-STORYBOARD-V7-PDF '.entries[]|select(.id==$id)|.measured.width'
    plans/context/assets/registry-test-noema.json)" --min-h "$(jq -r --arg id ADOPT-U7-STORYBOARD-V7-PDF '.entries[]|select(.id==$id)|.measured.height' plans/context/assets/registry-test-noema.json)"; }
    && { test "pdf" != pdf || { test "$(wc -c < plans/context/units/unit-07/unit-07-storyboard-v7.pdf | tr -d " ")" = "$(jq -r --arg id ADOPT-U7-STORYBOARD-V7-PDF '.entries[]|select(.id==$id)|.measured.bytes'
    plans/context/assets/registry-test-noema.json)" && python3 plans/core/jobs/asset_checks.py pdf-pages plans/context/units/unit-07/unit-07-storyboard-v7.pdf --exact "$(jq -r --arg id ADOPT-U7-STORYBOARD-V7-PDF
    '.entries[]|select(.id==$id)|.measured.pages' plans/context/assets/registry-test-noema.json)"; }; }
- kind: diff_scope
  path: plans/context/assets/registry-test-noema.json
  check: python3 plans/core/jobs/jobs.py check ASSET-ADOPT-U7T-noema-R8 --changed plans/context/assets/registry-test-noema.json,plans/job_instances/ASSET-ADOPT-U7T-noema-R8.md,plans/hq/inbox_noema/ASSET-ADOPT-U7T-noema-R8-submit.md
    --before-dir $BEFORE_DIR --after-dir $AFTER_DIR
- kind: hq_note
  path: plans/hq/inbox_noema/ASSET-ADOPT-U7T-noema-R8-submit.md
  check: 'python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/ASSET-ADOPT-U7T-noema-R8-submit.md --instance ASSET-ADOPT-U7T-noema-R8 --keys result,plan_row --expect plan_row=ADOPT-U7-STORYBOARD-V7-PDF
    && grep -Eq ''^result: ([^ ]+ ){2,}[^ ]+'' plans/hq/inbox_noema/ASSET-ADOPT-U7T-noema-R8-submit.md'
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: ASSET-ADOPT-U7T-noema-R8
type_version: 7
lifecycle: DONE
held_on: ''
objective: 'ASSET-ADOPT v6 test round R8 (noema): remint of BLOCKED R6 (A-52) — adopt unit-07 storyboard PDF plans/context/units/unit-07/unit-07-storyboard-v7.pdf into per-side test registry plans/context/assets/registry-test-noema.json
  as ADOPT-U7-STORYBOARD-V7-PDF; evidence plans/context/units/unit-07/REF.md now cites asset_path in full and PDF is in muse/sz-jobs; same input/version both sides; R7 is the queued U8 round; test entries
  never merge into canonical; CLAIMABLE lane pick, no hand run'
source:
- path: plans/context/units/unit-07/unit-07-storyboard-v7.pdf
  sha: 6d39bc8a17a0ecefd0a4e8efc958a6de5823c17b
- path: plans/context/units/unit-07/REF.md
  sha: 9f14e9ad16ef49c252d35c8632fc153fa4543d43
- path: plans/context/assets/registry-test-noema.json
  sha: ab293bae2fa6ac8f0a0c44bc8540272c3dd6f40e
- path: plans/context/STANDARDS.draft.json
  sha: adc2efa65dbe670ad9ad9750bf4a9a50335ef394
scope:
  video: section-zero
  unit: unit-07
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/context/assets/registry-test-noema.json
- plans/job_instances/ASSET-ADOPT-U7T-noema-R8.md
- plans/hq/inbox_noema/ASSET-ADOPT-U7T-noema-R8-submit.md
target_paths:
- /entries/*
may_create_paths:
- /entries/*
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
maker_run: ''
held_since: '2026-12-17T01:08:31+00:00'
held_minutes: 0
done_at: '2026-12-17T02:12:18+00:00'
own_minutes: 3.1
attempts: 1
registry_file: plans/context/assets/registry-test-noema.json
plan_row: ADOPT-U7-STORYBOARD-V7-PDF
medium: pdf
unit: unit-07
pdf_sha: 2745c88571fc2e83dd31801928e69b1dfc1368366f49b7ce6221535bb5c7c8e6
pdf_path: plans/context/units/unit-07/unit-07-storyboard-v7.pdf
asset_path: plans/context/units/unit-07/unit-07-storyboard-v7.pdf
evidence_path: plans/context/units/unit-07/REF.md
evidence_sha: 299ebea7d7e4a86a61cb0db002cd9c5bf91f7363f2da23f43a7e6b513b11a55e
image_min_px:
- 1920
- 1080
lead_inbox: inbox_noema
priority: 1
side: noema
run_kind: test
input_sha: 53653e1eb8ba07bece470957fdf30835a56c743c
history:
- 2026-12-17T00:58:53+00:00 PLANNED->PENDING minted
- 2026-12-17T00:58:54+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-17T01:06:26+00:00 CLAIMABLE->CLAIMED by Forward-2003
- '2026-12-17T01:08:31+00:00 CLAIMED->BLOCKED step2 evidence mismatch at fresh head bcc662239ee1: source REF.md blob at head 8d47e40f39d3 != pinned 9f14e9ad16ef, sha256(REF)=5cc9e14b35bab55bd8072e6f0dcbf4ed00f11dfb8ab32df7ff3b7c718baaf11c
  != evidence_sha 299ebea7d7e4a86a61cb0db002cd9c5bf91f7363f2da23f43a7e6b513b11a55e, and REF at head does not cite asset_path plans/context/units/unit-07/unit-07-storyboard-v7.pdf verbatim (grep -F exit
  1); pinned REF blob verified correct (sha256 matches, cites path), head REF regressed; PDF itself matches pdf_sha 2745c885 and blob pin; registry untouched, no entry appended; lead to restore REF citation
  or remint with new evidence pin, then reactivate-with-change'
- '2026-12-17T01:30:54+00:00 BLOCKED->CLAIMABLE attempt 1: input: no change needed — pinned REF.md blob 9f14e9ad landed at 8204f1d97 (01:07Z), after this instance landed at 178e41039 (01:04Z); Forward-2003
  checked head bcc662239, which predates it. Head REF sha256 299ebea7 == evidence_sha, cites asset_path verbatim. Landing-order race, not a regression; gate MAIN-2021r (jobcommit unlanded-pin) prevents
  recurrence. Same input as ravi R8 (input_sha 53653e1e).'
- 2026-12-17T02:09:14+00:00 CLAIMABLE->CLAIMED by Forward-2100
- 2026-12-17T02:12:18+00:00 CLAIMED->RUNNING
- 2026-12-17T02:12:18+00:00 RUNNING->SUBMITTED output plans/context/assets/registry-test-noema.json
- 2026-12-17T02:31:12+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent
- 2026-12-17T02:31:13+00:00 IN_REVIEW->DONE
attempt_history:
- id: ASSET-ADOPT-U7T-noema-R8
  by: Forward-2003
  at: '2026-12-17T01:30:54+00:00'
  verdict: killed/reactivated
  cause: 'input: no change needed — pinned REF.md blob 9f14e9ad landed at 8204f1d97 (01:07Z), after this instance landed at 178e41039 (01:04Z); Forward-2003 checked head bcc662239, which predates it. Head
    REF sha256 299ebea7 == evidence_sha, cites asset_path verbatim. Landing-order race, not a regression; gate MAIN-2021r (jobcommit unlanded-pin) prevents recurrence. Same input as ravi R8 (input_sha 53653e1e).'
changes:
- 'input: no change needed — pinned REF.md blob 9f14e9ad landed at 8204f1d97 (01:07Z), after this instance landed at 178e41039 (01:04Z); Forward-2003 checked head bcc662239, which predates it. Head REF
  sha256 299ebea7 == evidence_sha, cites asset_path verbatim. Landing-order race, not a regression; gate MAIN-2021r (jobcommit unlanded-pin) prevents recurrence. Same input as ravi R8 (input_sha 53653e1e).'
claimed_by: Forward-2100
claimed_at: '2026-12-17T02:09:14+00:00'
kill_at: '2026-12-17T02:19:14+00:00'
chain_strikes: 0
claimed_head: 084fa0fd9418801f44e8bb3f4d8d4c0bfe64b132
seal_output: plans/context/assets/registry-test-noema.json
side_review:
  by: Context-agent
  verdict: 'yes'
  evidence: 'Context 2114 cross-review: checks 0,2 exit 0, diff_scope unrerunnable A-53, sha/pages/bytes recomputed, entry once, 5/5 claims true'
  at: '2026-12-17T02:31:12+00:00'
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-17T02:31:12+00:00'
reviewed_at: '2026-12-17T02:31:13+00:00'
review_wait_minutes: 18.9
review:
  by: ravi-Context-agent
  verdict: 'yes'
  evidence: 'Context 2114 cross-review yes: registry_entry+hq_note exit 0, asset sha=pdf_sha, pages 17 bytes 10486349 recomputed, entry once'
  at: '2026-12-17T02:31:13+00:00'
---

# ASSET-ADOPT — Adopt a pre-existing live asset into the registry

## 1. Start
Adopt one asset that is already live (built before the registry existed) into the registry without rebuilding it: record what it is, where it is, its recomputed sha256, and the evidence that it was approved or used. Adoption is registration, never approval and never production: no producer child is minted, no asset bytes change, and status stays registered until ASSET-PACK-REVIEW approves. If an entry with this plan_row or this asset_path already exists, refuse: a second adoption of the same asset is a duplicate, not a variant (ab_role none). Test rounds (run_kind test) write a per-side registry copy, registry_file plans/context/assets/registry-test-<side>.json with the same asset/evidence pins, so both sides can run the same input without colliding on duplicate-adoption refusal; test entries never merge into the canonical registry, and production rounds write the canonical registry only — mint refuses a test copy in a production mint and the canonical registry in a test mint (r-1230, agreed n-2251/n-2262).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. instance front matter: plan_row, asset_path, evidence_path, evidence_sha, registry_file, pdf_sha
2. the evidence file itself, read whole: it must name this asset or its unit approval, not merely exist
3. the registry at sha: confirm no entry carries this plan_row or asset_path before appending
4. visual standards group (image_min_px); template/lifecycle

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Verify evidence (1 min): sha256(evidence_path) equals evidence_sha and the evidence cites asset_path verbatim (grep -F in the deliverable check, not reviewer-only); mismatch or unnamed asset = HELD held_on evidence, never adopt on existence alone. Registry writes serialise per registry_file; mint rule: target_files includes registry_file + instance file + note path; may_create_paths names /entries/* (registry entries is a list, append ptr is /entries/<index>; the entry check binds plan_row exactly; /entries/<plan_row> refuses every append — ASSET-ADOPT-U2-ravi-T1 BLOCKED).
3. Append exactly one entry {id:<plan_row>, status:registered, origin:adopted, medium, role, unit, pdf_sha, asset_path, asset_sha256=sha256(asset_path) recomputed here, evidence_path, evidence_sha, provenance{adopted_from, prior_use}, measured pinned by medium: pdf exactly {pages,bytes} (positive integers, bytes recomputed from asset file size and pages recomputed from the PDF itself via asset_checks pdf-pages, never claimed (objquest22); {pages,panels} refuses — r-1260 divergence), image exactly {width,height}, other medium non-empty object (shape pin owed its first star pair)}; no producer_instance (there was no producer job), exact key set only — any extra key (placement, approval, producer) refuses; medium/role must equal the mint fills; provenance requires adopted_from+prior_use; pdf_sha recomputed from pdf_path; image measured dims recomputed from asset bytes (asset_checks dims at claimed size); image measured width/height >= image_min_px; pdf measured.bytes equals the asset file byte count and measured.pages equals the recomputed PDF page count in the check, never claimed. (2 min)
4. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- Entry once by id and once by asset_path, status registered, origin adopted, bound to plan_row/unit/pdf_sha/evidence; fake 64-hex asset or evidence sha refuses (both recomputed); duplicate id or path refuses; producer_instance or placement fields refuse; unchanged-registry no-op refuses (entry absent); empty note refuses.
- Test round: entry lands only in registry-test-<side>.json; canonical registry.json untouched; production round: no registry-test file touched.

## 5. Report + git stamp
Subject: `<instance_id> adopt pre-existing asset into registry`
Trailers: `Job-Type: ASSET-ADOPT@v7` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Evidence does not name the asset: HELD, never FAILED-adopt; the mint was wrong, not the asset.
- Registry shape mismatch (test copy in production, canonical in test, wrong side's copy): mint refuses; never hand-edit around it.
