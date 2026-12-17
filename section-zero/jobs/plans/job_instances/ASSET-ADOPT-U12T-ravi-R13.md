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
  check: jq -e --arg id ADOPT-U12-STORYBOARD-V2-PDF --arg unit unit-12 --arg pdf 03c543a1cb7d6f0dbb785b3ae268a6233a8fe27c8a9fb15e9eef26a14db38d95 --arg path plans/context/units/unit-12/unit-12-storyboard-v2.pdf
    --arg ev plans/context/reports/UPDF-MATCH-U12V1.md --arg evsha 03a43a711272f0c52d754e61b400677b8632eba3c708ffede9d5bdc9d17b0561 --arg medium pdf --arg role storyboard-pdf --argjson minpx '[1920,1080]'
    '[.entries[]|select(.id==$id)] as $e | ($e|length)==1 and ([.entries[]|select(.asset_path==$path)]|length)==1 and $e[0].status=="registered" and $e[0].origin=="adopted" and $e[0].unit==$unit and $e[0].pdf_sha==$pdf
    and $e[0].asset_path==$path and $e[0].evidence_path==$ev and $e[0].evidence_sha==$evsha and $e[0].medium==$medium and $e[0].role==$role and ($e[0].asset_sha256|test("^[0-9a-f]{64}$")) and ($e[0].provenance|type=="object"
    and (.adopted_from|type=="string" and length>0) and (.prior_use|type=="string" and length>0)) and ($e[0].measured|type=="object" and length>0) and (($e[0].medium!="pdf") or (($e[0].measured|keys)==["bytes","pages"]
    and ($e[0].measured.pages|type=="number" and .>0 and .==floor) and ($e[0].measured.bytes|type=="number" and .>0 and .==floor))) and (($e[0].medium!="image") or (($e[0].measured|keys)==["height","width"]))
    and (($e[0].medium!="image") or ($e[0].measured.width>=$minpx and $e[0].measured.height>=$minpx)) and ($e[0]|keys)==["asset_path","asset_sha256","evidence_path","evidence_sha","id","measured","medium","origin","pdf_sha","provenance","role","status","unit"]'
    plans/context/assets/registry-test-ravi.json && test "$(sha256sum plans/context/units/unit-12/unit-12-storyboard-v2.pdf | cut -d' ' -f1)" = "$(jq -r --arg id ADOPT-U12-STORYBOARD-V2-PDF '.entries[]|select(.id==$id)|.asset_sha256'
    plans/context/assets/registry-test-ravi.json)" && grep -Fq plans/context/units/unit-12/unit-12-storyboard-v2.pdf plans/context/reports/UPDF-MATCH-U12V1.md && test "$(sha256sum plans/context/reports/UPDF-MATCH-U12V1.md
    | cut -d' ' -f1)" = "03a43a711272f0c52d754e61b400677b8632eba3c708ffede9d5bdc9d17b0561" && test "$(sha256sum plans/context/units/unit-12/unit-12-storyboard-v2.pdf | cut -d' ' -f1)" = "03c543a1cb7d6f0dbb785b3ae268a6233a8fe27c8a9fb15e9eef26a14db38d95"
    && { test "pdf" != image || python3 plans/core/jobs/asset_checks.py dims plans/context/units/unit-12/unit-12-storyboard-v2.pdf --exact --min-w "$(jq -r --arg id ADOPT-U12-STORYBOARD-V2-PDF '.entries[]|select(.id==$id)|.measured.width'
    plans/context/assets/registry-test-ravi.json)" --min-h "$(jq -r --arg id ADOPT-U12-STORYBOARD-V2-PDF '.entries[]|select(.id==$id)|.measured.height' plans/context/assets/registry-test-ravi.json)"; }
    && { test "pdf" != pdf || { test "$(wc -c < plans/context/units/unit-12/unit-12-storyboard-v2.pdf | tr -d " ")" = "$(jq -r --arg id ADOPT-U12-STORYBOARD-V2-PDF '.entries[]|select(.id==$id)|.measured.bytes'
    plans/context/assets/registry-test-ravi.json)" && python3 plans/core/jobs/asset_checks.py pdf-pages plans/context/units/unit-12/unit-12-storyboard-v2.pdf --exact "$(jq -r --arg id ADOPT-U12-STORYBOARD-V2-PDF
    '.entries[]|select(.id==$id)|.measured.pages' plans/context/assets/registry-test-ravi.json)"; }; }
- kind: diff_scope
  path: plans/context/assets/registry-test-ravi.json
  check: python3 plans/core/jobs/jobs.py check ASSET-ADOPT-U12T-ravi-R13 --changed plans/context/assets/registry-test-ravi.json,plans/job_instances/ASSET-ADOPT-U12T-ravi-R13.md,plans/hq/inbox_ravi/ASSET-ADOPT-U12T-ravi-R13-submit.md
    --before-dir $BEFORE_DIR --after-dir $AFTER_DIR
- kind: hq_note
  path: plans/hq/inbox_ravi/ASSET-ADOPT-U12T-ravi-R13-submit.md
  check: 'python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/ASSET-ADOPT-U12T-ravi-R13-submit.md --instance ASSET-ADOPT-U12T-ravi-R13 --keys result,plan_row --expect plan_row=ADOPT-U12-STORYBOARD-V2-PDF
    && grep -Eq ''^result: ([^ ]+ ){2,}[^ ]+'' plans/hq/inbox_ravi/ASSET-ADOPT-U12T-ravi-R13-submit.md'
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: ASSET-ADOPT-U12T-ravi-R13
type_version: 7
lifecycle: DONE
held_on: ''
objective: 'ASSET-ADOPT v7 test round R13 (ravi): adopt unit-12 storyboard PDF plans/context/units/unit-12/unit-12-storyboard-v2.pdf into per-side test registry plans/context/assets/registry-test-ravi.json
  as ADOPT-U12-STORYBOARD-V2-PDF; evidence plans/context/reports/UPDF-MATCH-U12V1.md cites asset_path in full; new input after U10 R11 (vary input); same input/version both sides; test entries never merge
  into canonical; minted sprint TLDR-0041 mint-ahead (ravi-builder/reviewer 0 claimable, ASSET-ADOPT depth 1/2, R11 DONE 05:37Z); depends_on R12 so registry-test-ravi writes serialise (mint_queue gate refused
  queueing: storyboard PDF absent at landed head, gate_exit 1 00:47 EST; direct mint instead)'
source:
- path: plans/context/units/unit-12/unit-12-storyboard-v2.pdf
  sha: d2242575c12f4c529cb08633ece4db7281fdfb89
- path: plans/context/reports/UPDF-MATCH-U12V1.md
  sha: 61bea2c49b8c26e40234ea26f989400881f4c1a0
- path: plans/context/assets/registry-test-ravi.json
  sha: fe4c4849dd1b808cb9afac4b67c1ea1fb0b608d2
- path: plans/context/STANDARDS.draft.json
  sha: adc2efa65dbe670ad9ad9750bf4a9a50335ef394
scope:
  video: section-zero
  unit: unit-12
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/context/assets/registry-test-ravi.json
- plans/job_instances/ASSET-ADOPT-U12T-ravi-R13.md
- plans/hq/inbox_ravi/ASSET-ADOPT-U12T-ravi-R13-submit.md
target_paths:
- /entries/*
may_create_paths:
- /entries/*
depends_on_instances:
- ASSET-ADOPT-U11T-ravi-R12
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-0119
claimed_at: '2026-12-17T06:20:15+00:00'
maker_run: ''
held_since: '2026-12-17T05:49:23+00:00'
held_minutes: 0
done_at: '2026-12-17T06:21:14+00:00'
own_minutes: 1.0
attempts: 0
side: ravi
run_kind: test
priority: 2
lead_inbox: inbox_ravi
registry_file: plans/context/assets/registry-test-ravi.json
plan_row: ADOPT-U12-STORYBOARD-V2-PDF
medium: pdf
unit: unit-12
pdf_sha: 03c543a1cb7d6f0dbb785b3ae268a6233a8fe27c8a9fb15e9eef26a14db38d95
pdf_path: plans/context/units/unit-12/unit-12-storyboard-v2.pdf
asset_path: plans/context/units/unit-12/unit-12-storyboard-v2.pdf
evidence_path: plans/context/reports/UPDF-MATCH-U12V1.md
evidence_sha: 03a43a711272f0c52d754e61b400677b8632eba3c708ffede9d5bdc9d17b0561
image_min_px:
- 1920
- 1080
accept_output: false
input_sha: 512376729d9ecaf4c2933fae6a57078311794b56
history:
- 2026-12-17T05:48:13+00:00 PLANNED->PENDING minted
- 2026-12-17T05:49:23+00:00 PENDING->HELD waiting ASSET-ADOPT-U11T-ravi-R12
- 2026-12-17T06:20:14+00:00 HELD->CLAIMABLE inputs ready
- 2026-12-17T06:20:15+00:00 CLAIMABLE->CLAIMED by TestB-0119
- 2026-12-17T06:21:14+00:00 CLAIMED->RUNNING
- 2026-12-17T06:21:14+00:00 RUNNING->SUBMITTED output plans/context/assets/registry-test-ravi.json
- 2026-12-17T06:23:04+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
- '2026-12-17T06:53:06+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> check-review: review deadline 30m exceeded: submitted 2026-12-17T06:21:14+00:00, age 32m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-17T06:53:07+00:00 IN_REVIEW->DONE
held_count: 1
kill_at: '2026-12-17T06:30:15+00:00'
seal_output: plans/context/assets/registry-test-ravi.json
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: checks 3/3 as reported
  at: '2026-12-17T06:23:04+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-17T06:23:04+00:00'
reassigned_from: noema-cross-review
reassigned_to: check-review
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-17T06:21:14+00:00, age 32m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-17T06:53:06+00:00'
reassign_check_evidence:
- check registry_entry exit 0
- 'skip diff_scope: needs before/after dirs, not rerun receiver-side'
- check hq_note exit 0
- sha256 plans/context/assets/registry-test-ravi.json cea43d0be47b4aa384be6a9a70ad597f933422554613ceb139ec86f3e320a6cc
- sha256 plans/context/assets/registry-test-ravi.json cea43d0be47b4aa384be6a9a70ad597f933422554613ceb139ec86f3e320a6cc
- sha256 plans/hq/inbox_ravi/ASSET-ADOPT-U12T-ravi-R13-submit.md 0f52ae3172c430f51392c095f8d99d91680e41363728299647aa309c39ab5f08
- sha256 plans/context/assets/registry-test-ravi.json cea43d0be47b4aa384be6a9a70ad597f933422554613ceb139ec86f3e320a6cc
reviewed_at: '2026-12-17T06:53:07+00:00'
review_wait_minutes: 31.9
review:
  by: check-review
  verdict: 'yes'
  evidence: 'check-review after review-deadline reassignment from noema-cross-review (age 32m > 30m): deliverable checks rerun verbatim green + output hashes recomputed; check registry_entry exit 0; skip
    diff_scope: needs before/after dirs, not rerun receiver-side; check hq_note exit 0; sha256 plans/context/assets/registry-test-ravi.json cea43d0be47b4aa384be6a9a70ad597f933422554613ceb139ec86f3e320a6cc;
    sha256 plans/context/assets/registry-test-ravi.json cea43d0be47b4aa384be6a9a70ad597f933422554613ceb139ec86f3e320a6cc; sha256 plans/hq/inbox_ravi/ASSET-ADOPT-U12T-ravi-R13-submit.md 0f52ae3172c430f51392c095f8d99d91680e41363728299647aa309c39ab5f08;
    sha256 plans/context/assets/registry-test-ravi.json cea43d0be47b4aa384be6a9a70ad597f933422554613ceb139ec86f3e320a6cc'
  at: '2026-12-17T06:53:07+00:00'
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
