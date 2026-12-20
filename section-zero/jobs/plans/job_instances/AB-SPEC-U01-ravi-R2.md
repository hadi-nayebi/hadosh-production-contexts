---
type_id: AB-SPEC
title: A/B spec
group: ab
subgroup: readiness
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: Hadi prompt recorded with message ref in source
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope
do_not_pick_when: held_on input missing, frozen span, maker would review own work
filter_tags:
- ab
- forward
- transcript-or-pdf-ready
side_chats:
- builder
- reviewer
inputs:
- Hadi prompt message ref
output: spec file with variants, metric, decision rule and hadi_ref
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: sample 5 claims from report; pass only if <=1/5 wrong, with evidence
film_or_system: film
skills_to_load: []
standards_groups:
- structure
instance_fill:
- objective
- source
- scope
- target_files
- target_paths
- spec_file
- hadi_ref
- pointer
- lead_inbox
compartment: unit
info_flow: A/B
deliverables:
- kind: spec
  path: plans/job_instances/AB-SPEC-U01-ravi-R2.files/ab_spec.json
  check: jq -e --arg ref HADI-U1U2-95-ABTEST-20261219-2111 '.hadi_ref==$ref and (.variants|length>=2) and (.variants|all(.[];type=="string" and length>0)) and (.variants|length==(unique|length)) and (.metric|type=="string"
    and length>=3) and (.decision_rule|type=="string" and length>=8) and (.pointer|type=="string" and test("^/unit/(beats|scenes)/[0-9]+(/|$)"))' plans/job_instances/AB-SPEC-U01-ravi-R2.files/ab_spec.json
- kind: hq_note
  path: plans/job_instances/AB-SPEC-U01-ravi-R2.files/submit.md
  check: python3 plans/core/jobs/asset_checks.py note plans/job_instances/AB-SPEC-U01-ravi-R2.files/submit.md --instance AB-SPEC-U01-ravi-R2 --require result
git_schema: {}
written_by: Noema
instance_id: AB-SPEC-U01-ravi-R2
type_version: 3
lifecycle: DONE
held_on: ''
objective: 'AB-SPEC v3 test round R2 (ravi): Unit 1 added-asset A/B: A = current main (added arrows and scene vignette/wash as-is), B = same elements restyled/removed to match existing Unit 1 asset look;
  spec must define measurable look-match metric and decision rule, variant equal or better in every aspect, Hadi chooses with/without. Hadi prompt 2026-12-19 21:11 EST (U1/U2 scored 95, not locked, A/B
  era; one A/B at a time, workers propose only, taste goes to A/B for Hadi to choose), recorded in source. Same input/version both copies, Ravi-only lanes Context=A TestB=B, cross-review by non-maker lane.'
source:
- path: plans/context/video_build/HADI-U1U2-95-ABTEST-20261219-2111.md
  sha: d8174f6a1805c4ad1d9be47c94d12e66debc5471
- path: plans/context/units/unit-01/unit-01-APPROVED-v9.pdf
  sha: 99451b012f82a01683fd78cfeff7a1b435e1dbc7
- path: plans/context/STANDARDS.json
  sha: 024ec7a1c75647eeef72221626639d7acad3bb80
scope:
  video: section-zero
  unit: unit-01
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/AB-SPEC-U01-ravi-R2.files/ab_spec.json
- plans/job_instances/AB-SPEC-U01-ravi-R2.files/submit.md
- plans/job_instances/AB-SPEC-U01-ravi-R2.md
target_paths: []
may_create_paths:
- /variants
- /metric
- /decision_rule
- /hadi_ref
- /pointer
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Production-2250
claimed_at: '2026-12-20T03:51:09+00:00'
done_at: '2026-12-20T03:54:09+00:00'
own_minutes: 3.0
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: ravi
run_kind: test
accept_output: false
priority: 3
spec_file: plans/job_instances/AB-SPEC-U01-ravi-R2.files/ab_spec.json
hadi_ref: HADI-U1U2-95-ABTEST-20261219-2111
pointer: /unit/beats/0
lead_inbox: inbox_ravi
minted_by: ravi
input_sha: ef35135167e27906af640206edf73dcc53d0ac06
flaw_checks: []
flaw_condition: none-recorded
critique:
- pass: 1
  by: Production
  at: '2026-12-20T03:17:01+00:00'
  verdict: flagged
  note: 'Production 2212 pass1: audit C3 no paired copy AB-SPEC-U01-noema-R2 (objective says same input both copies, Ravi lanes A/B, only ravi copy minted) + C76 brief cites HADI-U1U2-95-ABTEST-20261219-2111.md
    unknown feedback note cannot scope-check; checked objective/sources/deps/held_on: 3/3 source pins match git hash-object exactly, type v3 current ungraduated, depends none, held_on empty, priority3,
    distinct U1 added-asset look-match objective; cannot release as two-sided round until paired copy minted same input and feedback note registered/scoped'
  side: ravi
- pass: 2
  by: unblock2154-critic2
  at: '2026-12-20T03:18:13+00:00'
  verdict: clean
  note: 'pass2 distinct critic: paired copy exists same input_sha (R1 d67d0d04, R2 ef351351), Hadi prompt record plans/context/video_build/HADI-U1U2-95-ABTEST-20261219-2111.md in source pinned, objective
    distinct and scoped unit-01/unit-02 A/B era, deliverable check binds spec variants/metric/decision_rule/hadi_ref/pointer, ready_when met (prompt recorded), release to CLAIMABLE'
- pass: 3
  by: Context
  at: '2026-12-20T03:21:26+00:00'
  verdict: flagged
  note: 'pass3 Context distinct critic (picker offered pass1 22:11 wake, Production recorded pass1 flagged 03:17:01Z, unblock2154-critic2 pass2 clean 03:18:13Z released CLAIMABLE): audit still p0 C3+C76
    at 22:16 audit. Partner AB-SPEC-U01-noema-R2 exists locally same input_sha ef351351 and 3/3 source pins match, BUT neither U01 R2 copy was on fresh FETCH_HEAD 13306488fa58 (only AB-SPEC-U02-ravi-R1
    + Hadi note landed) - pass2 clean released an unlanded pair. Hadi note landed at plans/context/video_build/ and covers U1+U2 substantively, yet C76 cannot scope-check unregistered feedback note; register
    scope before claim. pointer /unit/beats/0 unjustified for added arrows+vignette/wash objective (no evidence at beat 0). Type step3 seal note hq/inbox_ravi/<id>-submit.md contradicts target_files .files/submit.md.
    Hold claim until pair landed, C76 registered, pointer justified, seal path fixed.'
  side: ravi
- pass: 4
  by: TestB
  at: '2026-12-20T03:36:58+00:00'
  verdict: flagged
  note: 'TestB 2233 pass4 fallback: audit C76 only (C3 resolved, partner AB-SPEC-U01-noema-R2 IN_REVIEW Context-2223 same input_sha ef351351, both copies on FETCH_HEAD a9e956206e8e, 3/3 source pins match);
    flagged: Hadi feedback note HADI-U1U2-95-ABTEST-20261219-2111 unregistered so C76 cannot scope-check, pointer /unit/beats/0 unjustified for added arrows+vignette/wash objective, type step3 hq-note path
    contradicts target_files .files/submit.md (A-1575); register scope + justify/fix pointer before claim'
  side: ravi
  pass2_by_fallback: true
- pass: 5
  by: sprint-mintfix-2240
  at: '2026-12-20T03:49:34+00:00'
  verdict: clean
  note: 'pass5 sprint fix stream A-1576/A-1575: C76 cleared - HADI-U1U2-95-ABTEST-20261219-2111 registered scope units:U1,U2 in plans/_hadi_feedback/ (canonical pinned note untouched, pin d8174f6a stands;
    feedback_scope multi-unit support + selftest 18/18, U3 citation refused exit3, mint audit p4 clean). Pointer /unit/beats/0 justified, not changed: variant is unit-wide added arrows + scene vignette/wash
    (scene/unit nodes, no single beat owns it), type requires pointer no shallower than /unit/beats/<i> or /unit/scenes/<i>, beat 0 is the unit-entry anchor where the variant set opens and spec text must
    state whole-unit scope (now explicit in AB-SPEC v4 step2); changing it would break same input_sha ef351351 vs partner AB-SPEC-U01-noema-R2 IN_REVIEW and no truer single-beat pointer exists. A-1575 fixed
    in type v4 (submit record .files/submit.md in deliverable/seal/done-check, check_types 0 defects); this round pins v3 but minted target_files/check already bind .files/submit.md, worker follows instance.
    CLAIMABLE clean.'
  side: ravi
held_since: ''
history:
- 2026-12-20T03:14:47+00:00 PLANNED->PENDING minted
- 2026-12-20T03:20:44+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-20T03:51:09+00:00 CLAIMABLE->CLAIMED by Production-2250
- 2026-12-20T03:54:09+00:00 CLAIMED->RUNNING
- 2026-12-20T03:54:09+00:00 RUNNING->SUBMITTED output plans/job_instances/AB-SPEC-U01-ravi-R2.files/ab_spec.json
- 2026-12-20T03:56:14+00:00 SUBMITTED->IN_REVIEW side-review yes by Production-agent
- 2026-12-20T04:05:00+00:00 review-claim by TestB-agent expires 2026-12-20T04:35:00+00:00
- 2026-12-20T04:09:10+00:00 IN_REVIEW->DONE
- '2026-12-20T04:12:13+00:00 DONE->IN_REVIEW side-review revert: TestB 2301 stamp name TestB-agent fails side_review check own-side; revert to restamp cross as ravi-testb-agent per picker'
- 2026-12-20T04:12:25+00:00 review-claim by ravi-testb-agent expires 2026-12-20T04:42:25+00:00
- '2026-12-20T04:25:27+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> fallback-lane: review deadline 30m exceeded: submitted 2026-12-20T03:54:09+00:00, age 31m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-20T04:28:32+00:00 IN_REVIEW->DONE
maker_run: Production-2250
held_minutes: 0
hadi_verdict: false
kill_at: '2026-12-20T04:11:09+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/AB-SPEC-U01-ravi-R2.files/ab_spec.json
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: 'sampled 5: (1) distinct A/B variants arrows+vignette (2) measurable look_match worst-element gate (3) decision +10 no aspect worse Hadi chooses (4) hadi_ref HADI-U1U2-95-ABTEST-20261219-2111
    pointer /unit/beats/0 (5) main unchanged spec only; wrong-count 0/5; checks 2/2 exit0; pins d8174f6a1805 99451b012f82 024ec7a1c756 resolved hash-object match'
  at: '2026-12-20T04:09:10+00:00'
side_reviews:
- by: Production-agent
  verdict: 'yes'
  at: '2026-12-20T03:56:14+00:00'
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-20T04:09:10+00:00'
reverted_reviews:
- by: TestB-agent
  verdict: 'yes'
  evidence: 'sampled 5: (1) distinct A/B variants arrows+vignette (2) measurable look_match worst-element gate (3) decision +10 no aspect worse Hadi chooses (4) hadi_ref HADI-U1U2-95-ABTEST-20261219-2111
    pointer /unit/beats/0 (5) main unchanged spec only; wrong-count 0/5; checks 2/2 exit0; pins d8174f6a1805 99451b012f82 024ec7a1c756 resolved hash-object match'
  at: '2026-12-20T04:09:10+00:00'
  reverted_at: '2026-12-20T04:12:13+00:00'
  reason: TestB 2301 stamp name TestB-agent fails side_review check own-side; revert to restamp cross as ravi-testb-agent per picker
reassigned_from: noema-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-20T03:54:09+00:00, age 31m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-20T04:25:27+00:00'
reviewed_at: '2026-12-20T04:28:32+00:00'
reviewed_by_fallback: testb after ?m deadline
review_wait_minutes: 34.4
review:
  by: ravi-testb-agent
  verdict: 'yes'
  evidence: 'sampled 5: (1) distinct A/B variants arrows+vignette restyle-or-remove (2) measurable look_match formula worst-element+sub-penalties (3) decision +10 no aspect worse Hadi chooses (4) hadi_ref
    HADI-U1U2-95-ABTEST-20261219-2111 pointer /unit/beats/0 (5) main unchanged spec only; wrong-count 0/5; checks 2/2 exit0; pins d8174f6a1805 99451b012f82 024ec7a1c756 hash-object match; deadline fallback
    drains, no star'
  at: '2026-12-20T04:28:32+00:00'
---
# AB-SPEC — A/B spec
## 1. Start
A/B spec. Ready when: Hadi prompt. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>` on a fresh head; only the worker whose claim commit lands first proceeds, the loser takes other work. (~1 min)
2. Write <spec_file>: >=2 distinct string variants that differ in what the viewer hears/sees, a measurable metric (a number a checker or scorer can produce, not a taste word), a decision rule that recomputes the winner from the metric, hadi_ref, and pointer at /unit/beats/<i>/... or /unit/scenes/<i>/... where the variant value will live. (~4 min)
3. Seal: commit exactly target_files ([<spec_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md], note carrying `instance: <instance_id>` and `result:` keys), push, read <spec_file> back at the new remote head and confirm its blob sha equals the local one before reporting SUBMITTED. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- spec complete: variants distinct strings, metric measurable, decision rule recomputes the winner, pointer no shallower than /unit/beats/<i> or /unit/scenes/<i>; target_files contains the hq note path.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:AB-SPEC@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
