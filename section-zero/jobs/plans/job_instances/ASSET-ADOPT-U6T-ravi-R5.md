---
type_id: ASSET-ADOPT
title: Adopt a pre-existing live asset into the registry
group: asset
subgroup: readiness
version: 6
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
  check: jq -e --arg id ADOPT-U6-STORYBOARD-V4-PDF --arg unit unit-06 --arg pdf bfd980f5ce995712127bfc5ed0164c19adc9b9a097dc823060f340164776e074 --arg path plans/context/units/unit-06/unit-06-storyboard-v4.pdf
    --arg ev plans/context/units/unit-06/CARRY_CHECK_U5.md --arg evsha 73dd316f08ea537b6f8ec1f8c8d26cc2813b3508f877a3aa395967f8282e0200 --arg medium pdf --arg role storyboard-pdf --argjson minpx '[1920,1080]'
    '[.entries[]|select(.id==$id)] as $e | ($e|length)==1 and ([.entries[]|select(.asset_path==$path)]|length)==1 and $e[0].status=="registered" and $e[0].origin=="adopted" and $e[0].unit==$unit and $e[0].pdf_sha==$pdf
    and $e[0].asset_path==$path and $e[0].evidence_path==$ev and $e[0].evidence_sha==$evsha and $e[0].medium==$medium and $e[0].role==$role and ($e[0].asset_sha256|test("^[0-9a-f]{64}$")) and ($e[0].provenance|type=="object"
    and (.adopted_from|type=="string" and length>0) and (.prior_use|type=="string" and length>0)) and ($e[0].measured|type=="object" and length>0) and (($e[0].medium!="pdf") or (($e[0].measured|keys)==["bytes","pages"]
    and ($e[0].measured.pages|type=="number" and .>0 and .==floor) and ($e[0].measured.bytes|type=="number" and .>0 and .==floor))) and (($e[0].medium!="image") or (($e[0].measured|keys)==["height","width"]))
    and (($e[0].medium!="image") or ($e[0].measured.width>=$minpx and $e[0].measured.height>=$minpx)) and ($e[0]|keys)==["asset_path","asset_sha256","evidence_path","evidence_sha","id","measured","medium","origin","pdf_sha","provenance","role","status","unit"]'
    plans/context/assets/registry-test-ravi.json && test "$(sha256sum plans/context/units/unit-06/unit-06-storyboard-v4.pdf | cut -d' ' -f1)" = "$(jq -r --arg id ADOPT-U6-STORYBOARD-V4-PDF '.entries[]|select(.id==$id)|.asset_sha256'
    plans/context/assets/registry-test-ravi.json)" && grep -Fq plans/context/units/unit-06/unit-06-storyboard-v4.pdf plans/context/units/unit-06/CARRY_CHECK_U5.md && test "$(sha256sum plans/context/units/unit-06/CARRY_CHECK_U5.md
    | cut -d' ' -f1)" = "73dd316f08ea537b6f8ec1f8c8d26cc2813b3508f877a3aa395967f8282e0200" && test "$(sha256sum plans/context/units/unit-06/unit-06-storyboard-v4.pdf | cut -d' ' -f1)" = "bfd980f5ce995712127bfc5ed0164c19adc9b9a097dc823060f340164776e074"
    && { test "pdf" != image || python3 plans/core/jobs/asset_checks.py dims plans/context/units/unit-06/unit-06-storyboard-v4.pdf --exact --min-w "$(jq -r --arg id ADOPT-U6-STORYBOARD-V4-PDF '.entries[]|select(.id==$id)|.measured.width'
    plans/context/assets/registry-test-ravi.json)" --min-h "$(jq -r --arg id ADOPT-U6-STORYBOARD-V4-PDF '.entries[]|select(.id==$id)|.measured.height' plans/context/assets/registry-test-ravi.json)"; } &&
    { test "pdf" != pdf || test "$(wc -c < plans/context/units/unit-06/unit-06-storyboard-v4.pdf | tr -d " ")" = "$(jq -r --arg id ADOPT-U6-STORYBOARD-V4-PDF '.entries[]|select(.id==$id)|.measured.bytes'
    plans/context/assets/registry-test-ravi.json)"; }
- kind: diff_scope
  path: plans/context/assets/registry-test-ravi.json
  check: python3 plans/core/jobs/jobs.py check ASSET-ADOPT-U6T-ravi-R5 --changed plans/context/assets/registry-test-ravi.json,plans/job_instances/ASSET-ADOPT-U6T-ravi-R5.md,plans/hq/inbox_ravi/ASSET-ADOPT-U6T-ravi-R5-submit.md
    --before-dir $BEFORE_DIR --after-dir $AFTER_DIR
- kind: hq_note
  path: plans/hq/inbox_ravi/ASSET-ADOPT-U6T-ravi-R5-submit.md
  check: 'python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/ASSET-ADOPT-U6T-ravi-R5-submit.md --instance ASSET-ADOPT-U6T-ravi-R5 --keys result,plan_row --expect plan_row=ADOPT-U6-STORYBOARD-V4-PDF
    && grep -Eq ''^result: ([^ ]+ ){2,}[^ ]+'' plans/hq/inbox_ravi/ASSET-ADOPT-U6T-ravi-R5-submit.md'
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: ASSET-ADOPT-U6T-ravi-R5
type_version: 6
lifecycle: DONE
held_on: ''
objective: 'ASSET-ADOPT v6 test round R5 (ravi): adopt pre-existing unit-06 storyboard PDF plans/context/units/unit-06/unit-06-storyboard-v4.pdf (Hadi-scored v4, in git; v5 PDF not in git) into per-side
  test registry plans/context/assets/registry-test-ravi.json as ADOPT-U6-STORYBOARD-V4-PDF; evidence plans/context/units/unit-06/CARRY_CHECK_U5.md names asset_path verbatim with sha256; new input after
  U1-U5 rounds (vary input); same input/version/standards pin both sides; test entries never merge into canonical registry.json; measured = recomputed {pages,bytes}; CLAIMABLE lane pick, no hand run; ask
  A-5'
source:
- path: plans/context/units/unit-06/unit-06-storyboard-v4.pdf
  sha: 4a14fde7db93621570a9257f83be061a3df1efab
- path: plans/context/units/unit-06/CARRY_CHECK_U5.md
  sha: 13fd164d2fa9f17b33badc6a064db6efc110d0b8
- path: plans/context/assets/registry-test-ravi.json
  sha: 275bf74aa686581f097ab8325ff18b3de27b2ae7
- path: plans/context/STANDARDS.draft.json
  sha: adc2efa65dbe670ad9ad9750bf4a9a50335ef394
scope:
  video: section-zero
  unit: unit-06
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/context/assets/registry-test-ravi.json
- plans/job_instances/ASSET-ADOPT-U6T-ravi-R5.md
- plans/hq/inbox_ravi/ASSET-ADOPT-U6T-ravi-R5-submit.md
target_paths:
- /entries/*
may_create_paths:
- /entries/*
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-1900
claimed_at: '2026-12-17T00:02:05+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-17T00:04:20+00:00'
own_minutes: 2.2
attempts: 0
plan_row: ADOPT-U6-STORYBOARD-V4-PDF
medium: pdf
unit: unit-06
pdf_sha: bfd980f5ce995712127bfc5ed0164c19adc9b9a097dc823060f340164776e074
pdf_path: plans/context/units/unit-06/unit-06-storyboard-v4.pdf
asset_path: plans/context/units/unit-06/unit-06-storyboard-v4.pdf
evidence_path: plans/context/units/unit-06/CARRY_CHECK_U5.md
evidence_sha: 73dd316f08ea537b6f8ec1f8c8d26cc2813b3508f877a3aa395967f8282e0200
image_min_px:
- 1920
- 1080
run_kind: test
priority: 1
side: ravi
registry_file: plans/context/assets/registry-test-ravi.json
lead_inbox: inbox_ravi
input_sha: 44c09e5ff1025db6524a6201ef8f5bbb9248e6bc
history:
- 2026-12-16T23:58:23+00:00 PLANNED->PENDING minted
- 2026-12-16T23:59:59+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-17T00:02:05+00:00 CLAIMABLE->CLAIMED by TestB-1900
- 2026-12-17T00:04:20+00:00 CLAIMED->RUNNING
- 2026-12-17T00:04:20+00:00 RUNNING->SUBMITTED output plans/context/assets/registry-test-ravi.json
- 2026-12-17T00:32:10+00:00 SUBMITTED->IN_REVIEW by Context-agent
- 2026-12-17T00:32:10+00:00 IN_REVIEW->DONE
- '2026-12-17T00:54:26+00:00 DONE->SUBMITTED side-review revert: own-side lane stamp (MAIN-1912f fallback) took the single cross-review slot; kept as side_review, cross-review from noema still owed (Hadi
  19:47, MAIN-1950r)'
- 2026-12-17T01:01:21+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent (C110, MAIN-1950r)
- 2026-12-17T03:04:53+00:00 IN_REVIEW->DONE
kill_at: '2026-12-17T00:12:05+00:00'
seal_output: plans/context/assets/registry-test-ravi.json
side_review:
  by: Context-agent
  verdict: 'yes'
  evidence: 'Context 1923 review fallback (A-29): deliverable checks registry_entry and hq_note rerun exit 0; recomputed asset sha256 bfd980f5...074 = pdf_sha = entry asset_sha256, evidence sha 73dd316f...000
    matches and CARRY_CHECK_U5 names asset_path verbatim, measured pages 15 bytes 8616944 recomputed from PDF, entry once in registry-test-ravi and absent from canonical registry.json; diff_scope check
    not rerun (needs seal-time BEFORE_DIR/AFTER_DIR)'
  at: '2026-12-17T00:32:10+00:00'
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-17T00:32:10+00:00'
reverted_reviews:
- by: Context-agent
  verdict: 'yes'
  evidence: 'Context 1923 review fallback (A-29): deliverable checks registry_entry and hq_note rerun exit 0; recomputed asset sha256 bfd980f5...074 = pdf_sha = entry asset_sha256, evidence sha 73dd316f...000
    matches and CARRY_CHECK_U5 names asset_path verbatim, measured pages 15 bytes 8616944 recomputed from PDF, entry once in registry-test-ravi and absent from canonical registry.json; diff_scope check
    not rerun (needs seal-time BEFORE_DIR/AFTER_DIR)'
  at: '2026-12-17T00:32:10+00:00'
  reverted_at: '2026-12-17T00:54:26+00:00'
  reason: own-side lane stamp (MAIN-1912f fallback) took the single cross-review slot; kept as side_review, cross-review from noema still owed (Hadi 19:47, MAIN-1950r)
reviewed_at: '2026-12-17T03:04:53+00:00'
review_wait_minutes: 180.6
review:
  by: noema-Execute-agent
  verdict: 'yes'
  evidence: 'cross-review Execute 2158: 5/5 sampled true, registry unique, sha match, bytes/pages recomputed'
  at: '2026-12-17T03:04:53+00:00'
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
3. Append exactly one entry {id:<plan_row>, status:registered, origin:adopted, medium, role, unit, pdf_sha, asset_path, asset_sha256=sha256(asset_path) recomputed here, evidence_path, evidence_sha, provenance{adopted_from, prior_use}, measured pinned by medium: pdf exactly {pages,bytes} (positive integers, bytes recomputed from asset file size; {pages,panels} refuses — r-1260 divergence), image exactly {width,height}, other medium non-empty object (shape pin owed its first star pair)}; no producer_instance (there was no producer job), exact key set only — any extra key (placement, approval, producer) refuses; medium/role must equal the mint fills; provenance requires adopted_from+prior_use; pdf_sha recomputed from pdf_path; image measured dims recomputed from asset bytes (asset_checks dims at claimed size); image measured width/height >= image_min_px; pdf measured.bytes equals the asset file byte count recomputed in the check, never claimed. (2 min)
4. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- Entry once by id and once by asset_path, status registered, origin adopted, bound to plan_row/unit/pdf_sha/evidence; fake 64-hex asset or evidence sha refuses (both recomputed); duplicate id or path refuses; producer_instance or placement fields refuse; unchanged-registry no-op refuses (entry absent); empty note refuses.
- Test round: entry lands only in registry-test-<side>.json; canonical registry.json untouched; production round: no registry-test file touched.

## 5. Report + git stamp
Subject: `<instance_id> adopt pre-existing asset into registry`
Trailers: `Job-Type: ASSET-ADOPT@v6` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Evidence does not name the asset: HELD, never FAILED-adopt; the mint was wrong, not the asset.
- Registry shape mismatch (test copy in production, canonical in test, wrong side's copy): mint refuses; never hand-edit around it.
