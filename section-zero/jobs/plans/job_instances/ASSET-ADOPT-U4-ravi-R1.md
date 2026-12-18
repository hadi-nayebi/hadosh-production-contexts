---
type_id: ASSET-ADOPT
title: Adopt a pre-existing live asset into the registry
group: asset
subgroup: readiness
version: 4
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
ready_when: asset file already live at asset_path with named evidence of prior approval/use at sha; registry file present at sha; no registry entry with id plan_row or asset_path yet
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
  path: plans/context/assets/registry.json
  check: jq -e --arg id ADOPT-U4-APPROVED-PDF --arg unit unit-04 --arg pdf f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044 --arg path plans/context/units/unit-04-APPROVED-v7.pdf --arg ev
    plans/context/units/unit-04/APPROVED.md --arg evsha 295e7fcc074a1cdb982940d216f394bf837fe08f593b2c090efa069ffe1ad5ad --arg medium pdf --arg role approved-unit-pdf --argjson minpx '[1920,1080]' '[.entries[]|select(.id==$id)]
    as $e | ($e|length)==1 and ([.entries[]|select(.asset_path==$path)]|length)==1 and $e[0].status=="registered" and $e[0].origin=="adopted" and $e[0].unit==$unit and $e[0].pdf_sha==$pdf and $e[0].asset_path==$path
    and $e[0].evidence_path==$ev and $e[0].evidence_sha==$evsha and $e[0].medium==$medium and $e[0].role==$role and ($e[0].asset_sha256|test("^[0-9a-f]{64}$")) and ($e[0].provenance|type=="object" and (.adopted_from|type=="string"
    and length>0) and (.prior_use|type=="string" and length>0)) and ($e[0].measured|type=="object" and length>0) and (($e[0].medium!="image") or ($e[0].measured.width>=$minpx and $e[0].measured.height>=$minpx))
    and ($e[0]|keys)==["asset_path","asset_sha256","evidence_path","evidence_sha","id","measured","medium","origin","pdf_sha","provenance","role","status","unit"]' plans/context/assets/registry.json &&
    test "$(sha256sum plans/context/units/unit-04-APPROVED-v7.pdf | cut -d' ' -f1)" = "$(jq -r --arg id ADOPT-U4-APPROVED-PDF '.entries[]|select(.id==$id)|.asset_sha256' plans/context/assets/registry.json)"
    && grep -Fq plans/context/units/unit-04-APPROVED-v7.pdf plans/context/units/unit-04/APPROVED.md && test "$(sha256sum plans/context/units/unit-04/APPROVED.md | cut -d' ' -f1)" = "295e7fcc074a1cdb982940d216f394bf837fe08f593b2c090efa069ffe1ad5ad"
    && test "$(sha256sum plans/context/units/unit-04-APPROVED-v7.pdf | cut -d' ' -f1)" = "f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044" && { test "pdf" != image || python3 plans/core/jobs/asset_checks.py
    dims plans/context/units/unit-04-APPROVED-v7.pdf --exact --min-w "$(jq -r --arg id ADOPT-U4-APPROVED-PDF '.entries[]|select(.id==$id)|.measured.width' plans/context/assets/registry.json)" --min-h "$(jq
    -r --arg id ADOPT-U4-APPROVED-PDF '.entries[]|select(.id==$id)|.measured.height' plans/context/assets/registry.json)"; }
- kind: diff_scope
  path: plans/context/assets/registry.json
  check: python3 plans/core/jobs/jobs.py check ASSET-ADOPT-U4-ravi-R1 --changed plans/context/assets/registry.json,plans/job_instances/ASSET-ADOPT-U4-ravi-R1.md,plans/hq/inbox_ravi/ASSET-ADOPT-U4-ravi-R1-submit.md
    --before-dir $BEFORE_DIR --after-dir $AFTER_DIR
- kind: hq_note
  path: plans/hq/inbox_ravi/ASSET-ADOPT-U4-ravi-R1-submit.md
  check: 'python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/ASSET-ADOPT-U4-ravi-R1-submit.md --instance ASSET-ADOPT-U4-ravi-R1 --keys result,plan_row --expect plan_row=ADOPT-U4-APPROVED-PDF
    && grep -Eq ''^result: ([^ ]+ ){2,}[^ ]+'' plans/hq/inbox_ravi/ASSET-ADOPT-U4-ravi-R1-submit.md'
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: ASSET-ADOPT-U4-ravi-R1
type_version: 4
lifecycle: CANCELLED
held_on: 'ASSET-ADOPT not graduated: absent from star ledger (0 stars; graduated 6/101 are the PDF types), so lane_wake run_kind_gate refuses run_kind production; minted early sprint 1638. Release: ASSET-ADOPT
  earns 5 stars + real-path confirmation at this pinned v4 (or re-mint at graduated version), then HELD->CLAIMABLE; do not run as production before that'
objective: 'ASSET-ADOPT v4 C092 registry fill: adopt Hadi-approved unit-04 PDF plans/context/units/unit-04-APPROVED-v7.pdf into registry as ADOPT-U4-APPROVED-PDF; evidence plans/context/units/unit-04/APPROVED.md
  names asset_path verbatim and records Hadi approval; adoption is registration never approval; CLAIMABLE lane pick, no hand run; sprint 1638 answering n-2232'
source:
- path: plans/context/units/unit-04-APPROVED-v7.pdf
  sha: 706cbec7149886cda5eea1fecb4657dc37e8ca79
- path: plans/context/units/unit-04/APPROVED.md
  sha: 2f96a7436b50954d26010a17cd25848574967613
- path: plans/context/assets/registry.json
  sha: 6d749a9293f2cdcee8b4a08b4045fccea0d5eeea
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-04
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/context/assets/registry.json
- plans/job_instances/ASSET-ADOPT-U4-ravi-R1.md
- plans/hq/inbox_ravi/ASSET-ADOPT-U4-ravi-R1-submit.md
target_paths:
- /entries/ADOPT-U4-APPROVED-PDF
may_create_paths:
- /entries/ADOPT-U4-APPROVED-PDF
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
maker_run: ''
held_since: '2026-12-16T21:59:45+00:00'
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
registry_file: plans/context/assets/registry.json
plan_row: ADOPT-U4-APPROVED-PDF
medium: pdf
unit: unit-04
pdf_sha: f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044
pdf_path: plans/context/units/unit-04-APPROVED-v7.pdf
asset_path: plans/context/units/unit-04-APPROVED-v7.pdf
evidence_path: plans/context/units/unit-04/APPROVED.md
evidence_sha: 295e7fcc074a1cdb982940d216f394bf837fe08f593b2c090efa069ffe1ad5ad
image_min_px:
- 1920
- 1080
lead_inbox: inbox_ravi
side: ravi
run_kind: production
priority: 5
input_sha: 0b85fb0f067351f8028f036969e32266397f53d3
history:
- 2026-12-16T21:42:03+00:00 PLANNED->PENDING minted
- 2026-12-16T21:42:23+00:00 PENDING->CLAIMABLE inputs ready
- '2026-12-16T21:59:45+00:00 CLAIMABLE->HELD ASSET-ADOPT not graduated: absent from star ledger (0 stars; graduated 6/101 are the PDF types), so lane_wake run_kind_gate refuses run_kind production; minted
  early sprint 1638. Release: ASSET-ADOPT earns 5 stars + real-path confirmation at this pinned v4 (or re-mint at graduated version), then HELD->CLAIMABLE; do not run as production before that'
- '2026-12-18T08:34:22+00:00 HELD->CANCELLED TLDR-0328h blocked-clearing: batch flaw delete, never repair (Hadi 2026-12-17 14:52) - production instance of ungraduated ASSET-ADOPT (1/5 stars, ledger 2026-12-18)
  pinned stale v4 vs current v7, HELD since 2026-12-16; production mints only after graduation at graduated version, remint then'
kill_at: ''
---

# ASSET-ADOPT — Adopt a pre-existing live asset into the registry

## 1. Start
Adopt one asset that is already live (built before the registry existed) into the registry without rebuilding it: record what it is, where it is, its recomputed sha256, and the evidence that it was approved or used. Adoption is registration, never approval and never production: no producer child is minted, no asset bytes change, and status stays registered until ASSET-PACK-REVIEW approves. If an entry with this plan_row or this asset_path already exists, refuse: a second adoption of the same asset is a duplicate, not a variant (ab_role none).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. instance front matter: plan_row, asset_path, evidence_path, evidence_sha, registry_file, pdf_sha
2. the evidence file itself, read whole: it must name this asset or its unit approval, not merely exist
3. the registry at sha: confirm no entry carries this plan_row or asset_path before appending
4. visual standards group (image_min_px); template/lifecycle

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Verify evidence (1 min): sha256(evidence_path) equals evidence_sha and the evidence cites asset_path verbatim (grep -F in the deliverable check, not reviewer-only); mismatch or unnamed asset = HELD held_on evidence, never adopt on existence alone. Registry writes serialise per registry_file; mint rule: target_files includes registry_file + instance file + note path; may_create_paths names exactly /entries/<plan_row> (CREATE only).
3. Append exactly one entry {id:<plan_row>, status:registered, origin:adopted, medium, role, unit, pdf_sha, asset_path, asset_sha256=sha256(asset_path) recomputed here, evidence_path, evidence_sha, provenance{adopted_from, prior_use}, measured{width,height,...}}; no producer_instance (there was no producer job), exact key set only — any extra key (placement, approval, producer) refuses; medium/role must equal the mint fills; provenance requires adopted_from+prior_use; pdf_sha recomputed from pdf_path; image measured dims recomputed from asset bytes (asset_checks dims at claimed size); image measured width/height >= image_min_px. (2 min)
4. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- Entry once by id and once by asset_path, status registered, origin adopted, bound to plan_row/unit/pdf_sha/evidence; fake 64-hex asset or evidence sha refuses (both recomputed); duplicate id or path refuses; producer_instance or placement fields refuse; unchanged-registry no-op refuses (entry absent); empty note refuses.

## 5. Report + git stamp
Subject: `<instance_id> adopt pre-existing asset into registry`
Trailers: `Job-Type: ASSET-ADOPT@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Evidence does not name the asset: HELD, never FAILED-adopt; the mint was wrong, not the asset.
