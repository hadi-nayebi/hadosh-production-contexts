---
type_id: ASSET-ADOPT
title: Adopt a pre-existing live asset into the registry
group: asset
subgroup: readiness
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
role: approved-unit-pdf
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
  check: jq -e --arg id ADOPT-U5-APPROVED-PDF --arg unit unit-05 --arg pdf cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d --arg path plans/context/units/unit-05-APPROVED-v7.pdf --arg ev
    plans/context/units/unit-05/APPROVED.md --arg evsha ded62534daa15343114242ea024e161648555a7fe178781af693289c52b30785 --arg medium pdf --arg role approved-unit-pdf --argjson minpx '[1920,1080]' '[.entries[]|select(.id==$id)]
    as $e | ($e|length)==1 and ([.entries[]|select(.asset_path==$path)]|length)==1 and $e[0].status=="registered" and $e[0].origin=="adopted" and $e[0].unit==$unit and $e[0].pdf_sha==$pdf and $e[0].asset_path==$path
    and $e[0].evidence_path==$ev and $e[0].evidence_sha==$evsha and $e[0].medium==$medium and $e[0].role==$role and ($e[0].asset_sha256|test("^[0-9a-f]{64}$")) and ($e[0].provenance|type=="object" and (.adopted_from|type=="string"
    and length>0) and (.prior_use|type=="string" and length>0)) and ($e[0].measured|type=="object" and length>0) and (($e[0].medium!="image") or ($e[0].measured.width>=$minpx and $e[0].measured.height>=$minpx))
    and ($e[0]|keys)==["asset_path","asset_sha256","evidence_path","evidence_sha","id","measured","medium","origin","pdf_sha","provenance","role","status","unit"]' plans/context/assets/registry-test-noema.json
    && test "$(sha256sum plans/context/units/unit-05-APPROVED-v7.pdf | cut -d' ' -f1)" = "$(jq -r --arg id ADOPT-U5-APPROVED-PDF '.entries[]|select(.id==$id)|.asset_sha256' plans/context/assets/registry-test-noema.json)"
    && grep -Fq plans/context/units/unit-05-APPROVED-v7.pdf plans/context/units/unit-05/APPROVED.md && test "$(sha256sum plans/context/units/unit-05/APPROVED.md | cut -d' ' -f1)" = "ded62534daa15343114242ea024e161648555a7fe178781af693289c52b30785"
    && test "$(sha256sum plans/context/units/unit-05-APPROVED-v7.pdf | cut -d' ' -f1)" = "cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d" && { test "pdf" != image || python3 plans/core/jobs/asset_checks.py
    dims plans/context/units/unit-05-APPROVED-v7.pdf --exact --min-w "$(jq -r --arg id ADOPT-U5-APPROVED-PDF '.entries[]|select(.id==$id)|.measured.width' plans/context/assets/registry-test-noema.json)"
    --min-h "$(jq -r --arg id ADOPT-U5-APPROVED-PDF '.entries[]|select(.id==$id)|.measured.height' plans/context/assets/registry-test-noema.json)"; }
- kind: diff_scope
  path: plans/context/assets/registry-test-noema.json
  check: python3 plans/core/jobs/jobs.py check ASSET-ADOPT-U5T-noema-R4 --changed plans/context/assets/registry-test-noema.json,plans/job_instances/ASSET-ADOPT-U5T-noema-R4.md,plans/hq/inbox_noema/ASSET-ADOPT-U5T-noema-R4-submit.md
    --before-dir $BEFORE_DIR --after-dir $AFTER_DIR
- kind: hq_note
  path: plans/hq/inbox_noema/ASSET-ADOPT-U5T-noema-R4-submit.md
  check: 'python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/ASSET-ADOPT-U5T-noema-R4-submit.md --instance ASSET-ADOPT-U5T-noema-R4 --keys result,plan_row --expect plan_row=ADOPT-U5-APPROVED-PDF
    && grep -Eq ''^result: ([^ ]+ ){2,}[^ ]+'' plans/hq/inbox_noema/ASSET-ADOPT-U5T-noema-R4-submit.md'
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: ASSET-ADOPT-U5T-noema-R4
type_version: 5
lifecycle: DONE
held_on: ''
objective: 'ASSET-ADOPT v5 test round R4 (noema): adopt Hadi-approved unit-05 PDF plans/context/units/unit-05-APPROVED-v7.pdf into per-side test registry plans/context/assets/registry-test-noema.json as
  ADOPT-U5-APPROVED-PDF; evidence plans/context/units/unit-05/APPROVED.md names asset_path verbatim; same input both sides, mirror of ASSET-ADOPT-U5T-ravi-R4 (r-1260); test entries never merge into canonical
  registry.json; measured = recomputed {pages, bytes} exactly, no other keys (owner-score queueR310: shape divergence major); CLAIMABLE lane pick, no hand run; queueR310'
source:
- path: plans/context/units/unit-05-APPROVED-v7.pdf
  sha: ca143188f46419e9f2af2e5b1360f0f61c333402
- path: plans/context/units/unit-05/APPROVED.md
  sha: 8bdb585f40adf6675b081dccdc0a761d219d9479
- path: plans/context/assets/registry-test-noema.json
  sha: e8d2cda878c8f9beb979ac7f1d1887ee5956dc86
- path: plans/context/STANDARDS.draft.json
  sha: e506709f061ec376f7ef41924160da79c37d9989
scope:
  video: section-zero
  unit: unit-05
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/context/assets/registry-test-noema.json
- plans/job_instances/ASSET-ADOPT-U5T-noema-R4.md
- plans/hq/inbox_noema/ASSET-ADOPT-U5T-noema-R4-submit.md
target_paths:
- /entries/*
may_create_paths:
- /entries/*
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Execute-1831
claimed_at: '2026-12-16T23:33:28+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-16T23:34:22+00:00'
own_minutes: 0.9
attempts: 0
registry_file: plans/context/assets/registry-test-noema.json
plan_row: ADOPT-U5-APPROVED-PDF
medium: pdf
unit: unit-05
pdf_sha: cb3f9141f9ea73fb85f11b179065787bd1ba217bb7e628331a24fea12b758c0d
pdf_path: plans/context/units/unit-05-APPROVED-v7.pdf
asset_path: plans/context/units/unit-05-APPROVED-v7.pdf
evidence_path: plans/context/units/unit-05/APPROVED.md
evidence_sha: ded62534daa15343114242ea024e161648555a7fe178781af693289c52b30785
image_min_px:
- 1920
- 1080
lead_inbox: inbox_noema
side: noema
run_kind: test
priority: 1
completes_star_pair: true
history:
- 2026-12-16T23:25:07+00:00 PLANNED->PENDING minted
- 2026-12-16T23:25:12+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T23:33:28+00:00 CLAIMABLE->CLAIMED by Execute-1831
- 2026-12-16T23:34:22+00:00 CLAIMED->RUNNING
- 2026-12-16T23:34:22+00:00 RUNNING->SUBMITTED output plans/context/assets/registry-test-noema.json
- 2026-12-16T23:42:13+00:00 SUBMITTED->IN_REVIEW by ravi-tldr1839
- 2026-12-16T23:42:13+00:00 IN_REVIEW->DONE
kill_at: '2026-12-16T23:43:28+00:00'
seal_output: plans/context/assets/registry-test-noema.json
reviewed_at: '2026-12-16T23:42:13+00:00'
review_wait_minutes: 7.8
review:
  by: ravi-tldr1839
  verdict: 'yes'
  evidence: entry ADOPT-U5-APPROVED-PDF once in registry-test-noema; asset_sha256=pdf_sha cb3f9141 recomputed; evidence_sha ded62534 recomputed and names asset verbatim; measured pages37 bytes20849056 recomputed
    pdfinfo+size; exact key set; canonical untouched
  at: '2026-12-16T23:42:13+00:00'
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
3. Append exactly one entry {id:<plan_row>, status:registered, origin:adopted, medium, role, unit, pdf_sha, asset_path, asset_sha256=sha256(asset_path) recomputed here, evidence_path, evidence_sha, provenance{adopted_from, prior_use}, measured{width,height,...}}; no producer_instance (there was no producer job), exact key set only — any extra key (placement, approval, producer) refuses; medium/role must equal the mint fills; provenance requires adopted_from+prior_use; pdf_sha recomputed from pdf_path; image measured dims recomputed from asset bytes (asset_checks dims at claimed size); image measured width/height >= image_min_px. (2 min)
4. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- Entry once by id and once by asset_path, status registered, origin adopted, bound to plan_row/unit/pdf_sha/evidence; fake 64-hex asset or evidence sha refuses (both recomputed); duplicate id or path refuses; producer_instance or placement fields refuse; unchanged-registry no-op refuses (entry absent); empty note refuses.
- Test round: entry lands only in registry-test-<side>.json; canonical registry.json untouched; production round: no registry-test file touched.

## 5. Report + git stamp
Subject: `<instance_id> adopt pre-existing asset into registry`
Trailers: `Job-Type: ASSET-ADOPT@v5` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Evidence does not name the asset: HELD, never FAILED-adopt; the mint was wrong, not the asset.
- Registry shape mismatch (test copy in production, canonical in test, wrong side's copy): mint refuses; never hand-edit around it.
