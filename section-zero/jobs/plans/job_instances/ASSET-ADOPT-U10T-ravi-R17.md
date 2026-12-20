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
  path: plans/context/assets/registry-test-ravi.json
  check: jq -e --arg id ADOPT-U10-STORYBOARD-V1-PDF --arg unit unit-10 --arg pdf 05cecd5fd81ad9407de18e213c2e89ae3d40008321da0db08784b65201b6f00f --arg path plans/context/units/unit-10/unit-10-storyboard-v1.pdf
    --arg ev plans/context/reports/UPDF-MATCH-U10V1.md --arg evsha 0c9fa10079b99cfd79bb2e0daad0566a63ba155c795bffd549dfa456fabc6302 --arg medium pdf --arg role storyboard-pdf --argjson minpx '[1920,1080]'
    '[.entries[]|select(.id==$id)] as $e | ($e|length)==1 and ([.entries[]|select(.asset_path==$path)]|length)==1 and $e[0].status=="registered" and $e[0].origin=="adopted" and $e[0].unit==$unit and $e[0].pdf_sha==$pdf
    and $e[0].asset_path==$path and $e[0].evidence_path==$ev and $e[0].evidence_sha==$evsha and $e[0].medium==$medium and $e[0].role==$role and ($e[0].asset_sha256|test("^[0-9a-f]{64}$")) and ($e[0].provenance|type=="object"
    and (.adopted_from|type=="string" and length>0) and (.prior_use|type=="string" and length>0)) and ($e[0].measured|type=="object" and length>0) and (($e[0].medium!="pdf") or (($e[0].measured|keys)==["bytes","pages"]
    and ($e[0].measured.pages|type=="number" and .>0 and .==floor) and ($e[0].measured.bytes|type=="number" and .>0 and .==floor))) and (($e[0].medium!="image") or (($e[0].measured|keys)==["height","width"]))
    and (($e[0].medium!="image") or ($e[0].measured.width>=$minpx and $e[0].measured.height>=$minpx)) and ($e[0]|keys)==["asset_path","asset_sha256","evidence_path","evidence_sha","id","measured","medium","origin","pdf_sha","provenance","role","status","unit"]'
    plans/context/assets/registry-test-ravi.json && test "$(sha256sum plans/context/units/unit-10/unit-10-storyboard-v1.pdf | cut -d' ' -f1)" = "$(jq -r --arg id ADOPT-U10-STORYBOARD-V1-PDF '.entries[]|select(.id==$id)|.asset_sha256'
    plans/context/assets/registry-test-ravi.json)" && grep -Fq plans/context/units/unit-10/unit-10-storyboard-v1.pdf plans/context/reports/UPDF-MATCH-U10V1.md && test "$(sha256sum plans/context/reports/UPDF-MATCH-U10V1.md
    | cut -d' ' -f1)" = "0c9fa10079b99cfd79bb2e0daad0566a63ba155c795bffd549dfa456fabc6302" && test "$(sha256sum plans/context/units/unit-10/unit-10-storyboard-v1.pdf | cut -d' ' -f1)" = "05cecd5fd81ad9407de18e213c2e89ae3d40008321da0db08784b65201b6f00f"
    && { test "pdf" != image || python3 plans/core/jobs/asset_checks.py dims plans/context/units/unit-10/unit-10-storyboard-v1.pdf --exact --min-w "$(jq -r --arg id ADOPT-U10-STORYBOARD-V1-PDF '.entries[]|select(.id==$id)|.measured.width'
    plans/context/assets/registry-test-ravi.json)" --min-h "$(jq -r --arg id ADOPT-U10-STORYBOARD-V1-PDF '.entries[]|select(.id==$id)|.measured.height' plans/context/assets/registry-test-ravi.json)"; }
    && { test "pdf" != pdf || { test "$(wc -c < plans/context/units/unit-10/unit-10-storyboard-v1.pdf | tr -d " ")" = "$(jq -r --arg id ADOPT-U10-STORYBOARD-V1-PDF '.entries[]|select(.id==$id)|.measured.bytes'
    plans/context/assets/registry-test-ravi.json)" && python3 plans/core/jobs/asset_checks.py pdf-pages plans/context/units/unit-10/unit-10-storyboard-v1.pdf --exact "$(jq -r --arg id ADOPT-U10-STORYBOARD-V1-PDF
    '.entries[]|select(.id==$id)|.measured.pages' plans/context/assets/registry-test-ravi.json)"; }; }
- kind: diff_scope
  path: plans/context/assets/registry-test-ravi.json
  check: python3 plans/core/jobs/jobs.py check ASSET-ADOPT-U10T-ravi-R17 --changed plans/context/assets/registry-test-ravi.json,plans/job_instances/ASSET-ADOPT-U10T-ravi-R17.md,plans/job_instances/ASSET-ADOPT-U10T-ravi-R17.files/submit.md
    --before-dir $BEFORE_DIR --after-dir $AFTER_DIR
- kind: hq_note
  path: plans/job_instances/ASSET-ADOPT-U10T-ravi-R17.files/submit.md
  check: 'python3 plans/core/jobs/container_checks.py note plans/job_instances/ASSET-ADOPT-U10T-ravi-R17.files/submit.md --instance ASSET-ADOPT-U10T-ravi-R17 --keys result,plan_row --expect plan_row=ADOPT-U10-STORYBOARD-V1-PDF
    && grep -Eq ''^result: ([^ ]+ ){2,}[^ ]+'' plans/job_instances/ASSET-ADOPT-U10T-ravi-R17.files/submit.md'
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: ASSET-ADOPT-U10T-ravi-R17
type_version: 7
lifecycle: DONE
held_on: ''
objective: 'ASSET-ADOPT v7 test round R17 (ravi): adopt unit-10 storyboard PDF plans/context/units/unit-10/unit-10-storyboard-v1.pdf into per-side test registry plans/context/assets/registry-test-ravi.json
  as ADOPT-U10-STORYBOARD-V1-PDF; evidence plans/context/reports/UPDF-MATCH-U10V1.md; star-earning pair (ASSET-ADOPT 3/5, closest ungraduated), same input/version both copies, Ravi-only lanes Context=A
  TestB=B, cross-review by non-maker lane; test entries never merge into canonical registry. Delete+remint of flawed R15 (objective said V2, plan_row V1; A-1525/A-1532).'
source:
- path: plans/context/units/unit-10/unit-10-storyboard-v1.pdf
  sha: d90da4bc9aea66ad2ac3cb338779757204337348
- path: plans/context/reports/UPDF-MATCH-U10V1.md
  sha: 550233a34d84a0f4f8575575866424145933bdae
- path: plans/context/assets/registry-test-ravi.json
  sha: 200df4370777d9e3c63008c4c8daffe878b2e88a
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-10
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/context/assets/registry-test-ravi.json
- plans/job_instances/ASSET-ADOPT-U10T-ravi-R17.md
- plans/job_instances/ASSET-ADOPT-U10T-ravi-R17.files/submit.md
target_paths:
- /entries/*
may_create_paths:
- /entries/*
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Production-2228
claimed_at: '2026-12-20T03:29:54+00:00'
maker_run: Production-2228
held_since: ''
held_minutes: 0
done_at: '2026-12-20T03:32:33+00:00'
own_minutes: 2.6
attempts: 0
registry_file: plans/context/assets/registry-test-ravi.json
plan_row: ADOPT-U10-STORYBOARD-V1-PDF
medium: pdf
unit: unit-10
pdf_sha: 05cecd5fd81ad9407de18e213c2e89ae3d40008321da0db08784b65201b6f00f
pdf_path: plans/context/units/unit-10/unit-10-storyboard-v1.pdf
asset_path: plans/context/units/unit-10/unit-10-storyboard-v1.pdf
evidence_path: plans/context/reports/UPDF-MATCH-U10V1.md
evidence_sha: 0c9fa10079b99cfd79bb2e0daad0566a63ba155c795bffd549dfa456fabc6302
image_min_px:
- 1920
- 1080
lead_inbox: inbox_ravi
priority: 3
side: ravi
run_kind: test
accept_output: false
registry_sha: 200df4370777d9e3c63008c4c8daffe878b2e88a
flaw_checks: []
flaw_condition: none-recorded
same_input_reason: 'R16 never ran: held on stale PDF-focus hold, invalidated 2026-12-19 22:24; R17 is the same real input released claimable, not a rerun of completed work'
input_sha: a6070d82a25627f0199b1f46015a63949b7dd4c8
critique:
- pass: 1
  by: unblock2154-critic1
  at: '2026-12-20T03:26:55+00:00'
  verdict: clean
  note: 'pass1: remint of never-ran R16 (stale PDF-focus hold invalidated), asset 05cecd5f + evidence 0c9fa100 recompute, evidence cites full asset path, no duplicate plan_row/asset_path in per-side registry,
    same input_sha a6070d82 both copies, held_on empty claimable'
- pass: 2
  by: unblock2154-critic2
  at: '2026-12-20T03:28:23+00:00'
  verdict: clean
  note: 'pass2 distinct critic: objective/plan_row/check all ADOPT-U10-STORYBOARD-V1-PDF, per-side registry only, ready_when met (asset+evidence+registry present, not yet registered), release to CLAIMABLE'
minted_by: ravi
history:
- 2026-12-20T03:25:46+00:00 PLANNED->PENDING minted
- 2026-12-20T03:29:10+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-20T03:29:54+00:00 CLAIMABLE->CLAIMED by Production-2228
- 2026-12-20T03:32:33+00:00 CLAIMED->RUNNING
- 2026-12-20T03:32:33+00:00 RUNNING->SUBMITTED output plans/context/assets/registry-test-ravi.json
- 2026-12-20T03:34:41+00:00 SUBMITTED->IN_REVIEW side-review yes by Production-agent
- 2026-12-20T03:42:28+00:00 review-claim by TestB-agent expires 2026-12-20T04:12:28+00:00
- 2026-12-20T03:47:29+00:00 review-claim by TestB-agent expires 2026-12-20T04:17:29+00:00
- 2026-12-20T03:47:40+00:00 IN_REVIEW->DONE
kill_at: '2026-12-20T03:39:54+00:00'
step_stamps_missing: true
seal_output: plans/context/assets/registry-test-ravi.json
side_review:
  by: Production-agent
  verdict: 'yes'
  evidence: 'sampled 5 claims: (1) asset sha256 05cecd5f recomputes from unit-10-storyboard-v1.pdf; (2) evidence sha 0c9fa100 recomputes and cites asset path verbatim with claimed sha 05cecd5f matching;
    (3) measured pages 14 recomputed via asset_checks pdf-pages; (4) measured bytes 8129711 equals file size; (5) entry unique by id and asset_path, exact key set, status registered origin adopted, provenance
    carries 66.2 visual_gate FAIL; wrong-count 0/5; checks registry_entry+hq_note verbatim exit 0, diff_scope skip before/after'
  at: '2026-12-20T03:34:41+00:00'
side_reviews:
- by: Production-agent
  verdict: 'yes'
  at: '2026-12-20T03:34:41+00:00'
reviewed_at: '2026-12-20T03:47:40+00:00'
review_wait_minutes: 15.1
review:
  by: TestB-agent
  verdict: 'yes'
  evidence: 'checks registry_entry hq_note pass diff_scope env repeat A-85 reconstructed; sampled 5 claims: (1) registered ADOPT-U10-STORYBOARD-V1-PDF (2) registry-test-ravi.json (3) 14 pages (4) evidence
    sha verified (5) registration only not approval score66.2 gate FAIL; wrong 0/5; cite 66.2 blob a9e956206e8e'
  at: '2026-12-20T03:47:40+00:00'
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
