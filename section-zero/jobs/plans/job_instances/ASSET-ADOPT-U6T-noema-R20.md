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
  check: jq -e --arg id ADOPT-U6-RAVI-V16-PDF --arg unit unit-06 --arg pdf c7d725b74b41d4bbfcaa3c75454fad1f7f10cee22ad261cb6072acdc65815c55 --arg path plans/context/units/unit-06/unit-06-ravi-v16.pdf --arg
    ev plans/context/assets/ADOPT_U6_U8_FINAL_EVIDENCE.md --arg evsha 22a8ff3534e5b40eaf4a4e53b0a5bec7cc0ba07c1b1aea7855ed7bc46c35a4f7 --arg medium pdf --arg role storyboard-pdf --argjson minpx '[1920,1080]'
    '[.entries[]|select(.id==$id)] as $e | ($e|length)==1 and ([.entries[]|select(.asset_path==$path)]|length)==1 and $e[0].status=="registered" and $e[0].origin=="adopted" and $e[0].unit==$unit and $e[0].pdf_sha==$pdf
    and $e[0].asset_path==$path and $e[0].evidence_path==$ev and $e[0].evidence_sha==$evsha and $e[0].medium==$medium and $e[0].role==$role and ($e[0].asset_sha256|test("^[0-9a-f]{64}$")) and ($e[0].provenance|type=="object"
    and (.adopted_from|type=="string" and length>0) and (.prior_use|type=="string" and length>0)) and ($e[0].measured|type=="object" and length>0) and (($e[0].medium!="pdf") or (($e[0].measured|keys)==["bytes","pages"]
    and ($e[0].measured.pages|type=="number" and .>0 and .==floor) and ($e[0].measured.bytes|type=="number" and .>0 and .==floor))) and (($e[0].medium!="image") or (($e[0].measured|keys)==["height","width"]))
    and (($e[0].medium!="image") or ($e[0].measured.width>=$minpx and $e[0].measured.height>=$minpx)) and ($e[0]|keys)==["asset_path","asset_sha256","evidence_path","evidence_sha","id","measured","medium","origin","pdf_sha","provenance","role","status","unit"]'
    plans/context/assets/registry-test-noema.json && test "$(sha256sum plans/context/units/unit-06/unit-06-ravi-v16.pdf | cut -d' ' -f1)" = "$(jq -r --arg id ADOPT-U6-RAVI-V16-PDF '.entries[]|select(.id==$id)|.asset_sha256'
    plans/context/assets/registry-test-noema.json)" && grep -Fq plans/context/units/unit-06/unit-06-ravi-v16.pdf plans/context/assets/ADOPT_U6_U8_FINAL_EVIDENCE.md && test "$(sha256sum plans/context/assets/ADOPT_U6_U8_FINAL_EVIDENCE.md
    | cut -d' ' -f1)" = "22a8ff3534e5b40eaf4a4e53b0a5bec7cc0ba07c1b1aea7855ed7bc46c35a4f7" && test "$(sha256sum plans/context/units/unit-06/unit-06-ravi-v16.pdf | cut -d' ' -f1)" = "c7d725b74b41d4bbfcaa3c75454fad1f7f10cee22ad261cb6072acdc65815c55"
    && { test "pdf" != image || python3 plans/core/jobs/asset_checks.py dims plans/context/units/unit-06/unit-06-ravi-v16.pdf --exact --min-w "$(jq -r --arg id ADOPT-U6-RAVI-V16-PDF '.entries[]|select(.id==$id)|.measured.width'
    plans/context/assets/registry-test-noema.json)" --min-h "$(jq -r --arg id ADOPT-U6-RAVI-V16-PDF '.entries[]|select(.id==$id)|.measured.height' plans/context/assets/registry-test-noema.json)"; } && {
    test "pdf" != pdf || { test "$(wc -c < plans/context/units/unit-06/unit-06-ravi-v16.pdf | tr -d " ")" = "$(jq -r --arg id ADOPT-U6-RAVI-V16-PDF '.entries[]|select(.id==$id)|.measured.bytes' plans/context/assets/registry-test-noema.json)"
    && python3 plans/core/jobs/asset_checks.py pdf-pages plans/context/units/unit-06/unit-06-ravi-v16.pdf --exact "$(jq -r --arg id ADOPT-U6-RAVI-V16-PDF '.entries[]|select(.id==$id)|.measured.pages' plans/context/assets/registry-test-noema.json)";
    }; }
- kind: diff_scope
  path: plans/context/assets/registry-test-noema.json
  check: python3 plans/core/jobs/jobs.py check ASSET-ADOPT-U6T-noema-R20 --changed plans/context/assets/registry-test-noema.json,plans/job_instances/ASSET-ADOPT-U6T-noema-R20.md,plans/job_instances/ASSET-ADOPT-U6T-noema-R20.files/submit.md
    --before-dir $BEFORE_DIR --after-dir $AFTER_DIR
- kind: hq_note
  path: plans/job_instances/ASSET-ADOPT-U6T-noema-R20.files/submit.md
  check: 'python3 plans/core/jobs/container_checks.py note plans/job_instances/ASSET-ADOPT-U6T-noema-R20.files/submit.md --instance ASSET-ADOPT-U6T-noema-R20 --keys result,plan_row --expect plan_row=ADOPT-U6-RAVI-V16-PDF
    && grep -Eq ''^result: ([^ ]+ ){2,}[^ ]+'' plans/job_instances/ASSET-ADOPT-U6T-noema-R20.files/submit.md'
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: ASSET-ADOPT-U6T-noema-R20
type_version: 7
lifecycle: IN_REVIEW
held_on: ''
objective: 'ASSET-ADOPT v7 confirmation round R20 (noema): adopt Hadi-accepted-final unit-06 PDF plans/context/units/unit-06/unit-06-ravi-v16.pdf (accepted final by Hadi 2026-12-19 13:31 EST) into per-side
  test registry plans/context/assets/registry-test-noema.json as plan_row ADOPT-U6-RAVI-V16-PDF, evidence plans/context/assets/ADOPT_U6_U8_FINAL_EVIDENCE.md; D19 graduation confirmation (A-1593): lane-pair
  claim with skill pinned.'
source:
- path: plans/context/units/unit-06/unit-06-ravi-v16.pdf
  sha: 49c5a87606f306df931e97a4630d12494b54a75f
- path: plans/context/assets/ADOPT_U6_U8_FINAL_EVIDENCE.md
  sha: d5b043dff6ebf2ef5a8beba20457f69ddb3430b9
- path: plans/context/assets/registry-test-noema.json
  sha: b33c4a91ae7cf5bc3300de94fe892ccc3c6549e0
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-06
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/context/assets/registry-test-noema.json
- plans/job_instances/ASSET-ADOPT-U6T-noema-R20.md
- plans/job_instances/ASSET-ADOPT-U6T-noema-R20.files/submit.md
target_paths:
- /entries/*
may_create_paths:
- /entries/*
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-0035
claimed_at: '2026-12-20T05:38:05+00:00'
maker_run: TestB-0035
held_since: ''
held_minutes: 0
done_at: '2026-12-20T05:41:10+00:00'
own_minutes: 3.1
attempts: 0
side: noema
run_kind: test
priority: 2
lead_inbox: inbox_noema
registry_file: plans/context/assets/registry-test-noema.json
plan_row: ADOPT-U6-RAVI-V16-PDF
medium: pdf
unit: unit-06
pdf_sha: c7d725b74b41d4bbfcaa3c75454fad1f7f10cee22ad261cb6072acdc65815c55
pdf_path: plans/context/units/unit-06/unit-06-ravi-v16.pdf
asset_path: plans/context/units/unit-06/unit-06-ravi-v16.pdf
evidence_path: plans/context/assets/ADOPT_U6_U8_FINAL_EVIDENCE.md
evidence_sha: 22a8ff3534e5b40eaf4a4e53b0a5bec7cc0ba07c1b1aea7855ed7bc46c35a4f7
image_min_px:
- 1920
- 1080
registry_sha: b33c4a91ae7cf5bc3300de94fe892ccc3c6549e0
flaw_checks: []
flaw_condition: none-recorded
step_stamps_missing: true
input_sha: 1466e24722a9c9d2c2bd6761b068f3fe49bdc359
skill_path: plans/job_types/_skills/ASSET-ADOPT.skill.md
skill_sha: 5f170ef9c77acb900725d8b823766f69e73120f9c7449c76cbd22d3aa6520db2
critique:
- pass: 1
  by: gradconfirm-ravi
  at: '2026-12-20T05:33:14+00:00'
  verdict: fixed
  note: 'inputs exist and pass: asset sha c7d725b7=pdf_sha, evidence names asset_path verbatim sha 22a8ff35, plan_row absent from both test registries, same input both sides, registry-test-<side> only,
    skill file landed-queued so skill_sha pins at lane claim; audit clean'
  side: ravi
  fixes:
  - 'objective corrected pre-mint: U6 v16 accepted final 2026-12-19 13:31 EST (clone carried U8 stamp-80 text)'
- pass: 2
  by: gradconfirm-critic2
  at: '2026-12-20T05:36:44+00:00'
  verdict: clean
  note: 'independent p2: audit PENDING p1 clean; sources at pinned git-blob shas asset 49c5a876 evidence d5b043df registry-test-noema b33c4a91 standards 02ed877b; sha256 asset c7d725b7=pdf_sha evidence
    22a8ff35=evidence_sha and evidence names asset_path verbatim accepted-final 2026-12-19 13:31; same input_sha 1466e247 both sides, only per-side registry differs; objective R20 confirmation distinct
    (plan_row ADOPT-U6-RAVI-V16-PDF only in this pair, vs R5 storyboard-v4); held_on empty depends [] lifecycle PENDING; plan_row and asset_path absent from both test registries (ravi 15 entries, noema
    12); registry_file registry-test-noema.json only, no canonical/wrong-side in deliverables; 3 deliverable checks placeholders resolved (only BEFORE/AFTER_DIR runtime vars); skill plans/job_types/_skills/ASSET-ADOPT.skill.md
    exists floor-lint PASS via lane_wake skill_for, sha 5f170ef9 matches pinned skill_sha so lane claim pin holds'
  side: noema
minted_by: noema
history:
- 2026-12-20T05:31:47+00:00 PLANNED->PENDING minted
- 2026-12-20T05:37:44+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-20T05:38:05+00:00 CLAIMABLE->CLAIMED by TestB-0035
- 2026-12-20T05:41:10+00:00 CLAIMED->RUNNING
- 2026-12-20T05:41:10+00:00 RUNNING->SUBMITTED output plans/context/assets/registry-test-noema.json
- 2026-12-20T05:44:00+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
kill_at: '2026-12-20T05:48:05+00:00'
run_by_other_side: ravi-TestB Ravi-only second copy (Hadi 2026-12-19 16:42), claimable 0m
paired_makers:
- TestB
seal_output: plans/context/assets/registry-test-noema.json
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: registry ADOPT-U6-RAVI-V16-PDF 18 pages sampled (1) entry (2) 18p (3) bytes (4) sealed (5) queued wrong 0/5 cite c7d725b7 blob 22a8ff35
  at: '2026-12-20T05:44:00+00:00'
  independent: false
  maker_lane: testb
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-20T05:44:00+00:00'
  independent: false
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
