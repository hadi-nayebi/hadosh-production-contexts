---
type_id: UNIT-JSON
title: "Carry one unit's JSON from final PDF to Hadi's 100"
group: json
subgroup: unit-readiness
version: 10
status: draft-for-review
kind: composite
children: ["UNIT-FILL-PDF", "SCENE-CREATE", "SCENE-FILL", "BEAT-TEXT-FILL", "BEAT-AUDIO-LINK", "UNIT-AUDIO-FEEL", "BEAT-VISUAL-ADD", "BEAT-CHOREO-ADD", "UNIT-TRANSITION", "UNIT-SYNC-PDF", "JSON-CHECK", "UNIT-SCORE", "UNIT-STAMP80", "UNIT-APPLY", "UNIT-AUDIO-POLISH", "UNIT-FINAL100"]
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["json", "unit", "composite", "pdf-approved"]
ready_when: "the unit's PDF is stamped final (PDF-FINAL100 DONE for this unit; its text layer carries the scene list, one `scene: <scene_id>` line per scene) AND the unit file exists with beats[] (UNIT-CREATE and BEAT-CREATE DONE) AND no other UNIT-JSON is live or DONE for this scope.video,scope.unit (instance_checks one-open --key scope.video,scope.unit refuses)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "unit PDF not stamped final; another UNIT-JSON live or DONE for this video+unit (one-open --key scope.video,scope.unit refuses at claim); unit already at approval stage 100"
inputs: ["unit file @sha (beats[] present; approval-content deliverable is kind input_proof only, outside target_files: this parent writes no JSON and never commits it)", "the unit's final PDF @sha (text-layer scene list: one `scene: <scene_id>` line per scene; the close checker recomputes scene counts from it)", "asset registry @sha", "video + unit standards{} @sha"]
output: "every child instance minted once, in dependency order, each naming its exact inputs; this parent writes no JSON. UNIT-FINAL100 is the terminal child and the ONLY writer of /unit/approval stage 100; approval_sha is defined as /unit/approval/sha, the pre-stamp live COMMIT sha UNIT-FINAL100 approved (read at close, never a content hash and never a resolve value filled at mint, when it cannot exist yet); the parent closes after UNIT-FINAL100 is DONE by reading (never writing) the approval and proving live content still equals the file at approval_sha outside /unit/approval"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/instance_checks.py close <instance_id> --strict-children --expect-types UNIT-FILL-PDF,SCENE-CREATE,SCENE-FILL,BEAT-TEXT-FILL,BEAT-AUDIO-LINK,UNIT-AUDIO-FEEL,BEAT-VISUAL-ADD,BEAT-CHOREO-ADD,UNIT-TRANSITION,UNIT-SYNC-PDF,JSON-CHECK,UNIT-SCORE,UNIT-STAMP80,UNIT-AUDIO-POLISH,UNIT-FINAL100 --optional UNIT-APPLY --terminal UNIT-FINAL100 --pdf <final_pdf> --unit <unit_file> --scene-types SCENE-CREATE,SCENE-FILL --beat-types BEAT-TEXT-FILL,BEAT-AUDIO-LINK,BEAT-VISUAL-ADD,BEAT-CHOREO-ADD exits 0 (every child scope.video/scope.unit verified equal to the parent's and every beat child scope.scene verified in the recomputed PDF scene list, singleton children refused on non-empty scope.scene/scope.beat, a CANCELLED/INVALIDATED group superseded by a finished same type+scope group on a new source ignored so invalidate-and-remint closes; scene/beat counts and child scope ids recomputed by the checker from the pinned PDF scene list and unit beats[], never trusted from resolve or minter-filled --counts; terminal strictly after siblings; review maker_run and review.by == maker refused), then the non-maker reviewer reads the approval and approval-content check output; approval bound from the terminal child's unit-approval --sha with the exact approval record, strict duplicate-key parsers, zero-width-normalised string identities, exact scope key sets, children bound to their minted source/depends/target contract with claimed_at<=done_at and no future done_at, type-sensitive approval-content, strict known-key note with --no-failed --exact-keys"
film_or_system: film
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.video, scope.unit", "source=[final PDF @sha (scene list), unit file @sha (beats[]), asset registry @sha, standards @sha]", "target_files=[the exact initial child instance files plans/job_instances/<instance_id>-<CHILD-TYPE>-<scope>.md computed at mint from the PDF scene list and the unit beats[], plans/hq/<lead_inbox>/<instance_id>-submit.md], fixed at mint and NEVER edited after claim (target_files is an identity field the commit checker refuses to change on a claimed job); later UNIT-APPLY/gap-fix/re-score children are minted by OPS-INSTANCE-CREATE in its own instance and mint commit, declaring their own files in that mint record's target_files, and link here only through their own parent_instance = this instance, which is what the close check reads; <unit_file> approval-content is an input proof (deliverable kind input_proof), outside target_files and exempt from the commit-touches check, never committed by this parent", "target_paths=[] (this parent writes no JSON)", "may_create_paths=[]", "resolve={unit_file, final_pdf, lead_inbox} (no scene_count/beat_count: the close checker recomputes them from the pinned PDF and beats[]; no approval_sha: it is /unit/approval/sha, read at close)"]
info_flow: "assets+PDF->JSON"
compartment: unit
deliverables: [{"kind": "children", "path": "plans/job_instances/<instance_id>.md", "check": "python3 plans/core/jobs/instance_checks.py close <instance_id> --expect-types UNIT-FILL-PDF,SCENE-CREATE,SCENE-FILL,BEAT-TEXT-FILL,BEAT-AUDIO-LINK,UNIT-AUDIO-FEEL,BEAT-VISUAL-ADD,BEAT-CHOREO-ADD,UNIT-TRANSITION,UNIT-SYNC-PDF,JSON-CHECK,UNIT-SCORE,UNIT-STAMP80,UNIT-AUDIO-POLISH,UNIT-FINAL100 --optional UNIT-APPLY --terminal UNIT-FINAL100 --pdf <final_pdf> --unit <unit_file> --scene-types SCENE-CREATE,SCENE-FILL --beat-types BEAT-TEXT-FILL,BEAT-AUDIO-LINK,BEAT-VISUAL-ADD,BEAT-CHOREO-ADD --strict-children"}, {"kind": "json_path", "path": "<unit_file>#/unit/approval", "check": "python3 plans/core/jobs/instance_checks.py approval <unit_file> --parent <instance_id> --terminal UNIT-FINAL100"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require approval_sha,result --words result:3 --no-failed --exact-keys && python3 plans/core/jobs/instance_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --unit <unit_file>"}, {"kind": "input_proof", "path": "<unit_file>", "check": "python3 plans/core/jobs/instance_checks.py approval-content <unit_file> --parent <instance_id> --terminal UNIT-FINAL100"}]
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

# UNIT-JSON — Carry one unit's JSON from final PDF to Hadi's 100

## 1. Start
Own minutes cover only minting and closing; the work is in the children, and each child carries its own standards groups (this parent carries structure only: S1 every decision in JSON, S3 unit owns flat scenes[] and beats[]). The child wait is a HELD state, never own time.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the unit's final PDF @sha (text-layer scene list `scene: <scene_id>` lines) and the unit file @sha (beats[].id list); these two pinned sources, not resolve, are where scene/beat counts come from
2. plans/job_types/json/<CHILD>.md for each child type (ready_when, inputs, standards_groups)
3. open instances for this unit: python3 plans/core/jobs/jobs.py list, filtered by scope.unit

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim guard (0.5 min): `python3 plans/core/jobs/instance_checks.py one-open <instance_id> --key scope.video,scope.unit` must exit 0; non-zero → CANCELLED as duplicate, take other work.
3. Mint every known child in one commit (3 min), each with parent_instance = this instance, source = path@hex-sha pins (the PDF/registry/standards shas pinned here plus the unit file at the head its depends_on producers leave), non-empty target_files, and depends_on_instances in this order: UNIT-FILL-PDF → SCENE-CREATE (one per PDF scene) → SCENE-FILL (its scene) · BEAT-TEXT-FILL (one per beat, after UNIT-FILL-PDF) → BEAT-AUDIO-LINK (its beat's text) → UNIT-AUDIO-FEEL (all audio links) → BEAT-VISUAL-ADD (its beat's scene fill + audio link) → BEAT-CHOREO-ADD (its visual) → UNIT-TRANSITION (all choreo + audio feel) → UNIT-SYNC-PDF → JSON-CHECK → UNIT-SCORE → UNIT-STAMP80 → UNIT-AUDIO-POLISH → UNIT-FINAL100 (depends on every other child). Run `instance_checks.py missing <instance_id> --expect-types UNIT-FILL-PDF,SCENE-CREATE,SCENE-FILL,BEAT-TEXT-FILL,BEAT-AUDIO-LINK,UNIT-AUDIO-FEEL,BEAT-VISUAL-ADD,BEAT-CHOREO-ADD,UNIT-TRANSITION,UNIT-SYNC-PDF,JSON-CHECK,UNIT-SCORE,UNIT-STAMP80,UNIT-AUDIO-POLISH,UNIT-FINAL100 --pdf <final_pdf> --unit <unit_file> --scene-types SCENE-CREATE,SCENE-FILL --beat-types BEAT-TEXT-FILL,BEAT-AUDIO-LINK,BEAT-VISUAL-ADD,BEAT-CHOREO-ADD` → exit 0 before going on: it recomputes the per-scene/per-beat fan-out from the pinned PDF scene list and unit beats[] (exactly one live child per scene/beat id per scene/beat type, singleton scope.scene/scope.beat empty), so a mint missing one scene child refuses here, not at close; jobs.py mint refuses an existing id, so no child is minted twice.
4. Wait HELD on children (0 own min): `jobs.py state <instance_id> BLOCKED --note children` then `HELD --note children:<UNIT-FINAL100 child id>`; held_since is stamped and the wait never counts toward own minutes or the kill clock. Readiness is the engine (`jobs.py readiness`), not this parent: each child turns CLAIMABLE when its depends_on are DONE. Later children are minted by OPS-INSTANCE-CREATE in its own instance and mint commit (its target_files declare the new child files; this parent's target_files is never edited after claim, so no identity field changes) with parent_instance = this instance: one UNIT-APPLY per Hadi feedback item after UNIT-STAMP80, and a new JSON-CHECK + UNIT-SCORE on the new sha after gap fixes. Every later child — UNIT-APPLY, each gap-fix child, and each re-score JSON-CHECK/UNIT-SCORE — keeps parent_instance = this instance (the UNIT-SCORE that named the gaps is named in depends_on_instances, never as parent), so this close sees every later child. It re-points the still-unclaimed UNIT-STAMP80/UNIT-FINAL100 depends_on in the same fan-out commit.
5. Resume and close (1.5 min): when the terminal child is DONE, move HELD → CLAIMABLE and re-claim this same instance; run the close check (counts and scope ids recomputed from --pdf <final_pdf> and --unit <unit_file>), the approval check (stage 100 int, locked true, hadi_ref, sha equal to the sha UNIT-FINAL100 approved) and approval-content (live unit file equals the file at approval_sha = /unit/approval/sha, the pre-stamp live commit sha, with /unit/approval removed from both; a beat changed after approval refuses); this parent never writes approval, so the close cannot depend on itself.
6. Child scope keys (0 own min; applied inside step 3 mint, verified in step 5 close): every SCENE-* child carries scope.video,scope.unit,scope.scene=<scene id from the pinned PDF scene list>; every BEAT-* child carries scope.video,scope.unit,scope.scene,scope.beat=<beat id from unit beats[]>; singleton children (UNIT-FILL-PDF, UNIT-AUDIO-FEEL, UNIT-TRANSITION, UNIT-SYNC-PDF, JSON-CHECK, UNIT-SCORE, UNIT-STAMP80, UNIT-APPLY, UNIT-AUDIO-POLISH, UNIT-FINAL100) carry scope.video,scope.unit with scope.scene and scope.beat empty, so their group identity is type + video + unit + source. The close checker verifies every child's scope.video and scope.unit equal this parent's scope.video/scope.unit, recomputes the scene ids from the PDF text layer and the beat ids from beats[], refuses any child scope id set that differs, and refuses any beat child whose scope.scene is not in the recomputed PDF scene list, refuses non-empty scope.scene/scope.beat on singleton children (and scope.beat on scene children), and ignores a CANCELLED/INVALIDATED group superseded by a finished group of the same type+scope on a new source; scene_count/beat_count in resolve are not read. Every later child — UNIT-APPLY, each gap-fix child, and each re-score JSON-CHECK/UNIT-SCORE — keeps parent_instance = this instance (the UNIT-SCORE that named the gaps is named in depends_on_instances, never as parent), so this close sees every later child. Re-pointing depends_on is refused for any child already claimed (lifecycle not CLAIMABLE).
7. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- The mint commit touches exactly the initial `target_files` plus this instance's own job file, and the close commit touches only this instance's job file and the submit note; target_files never grows after claim (later children live in OPS-INSTANCE-CREATE's own mint record, linked by parent_instance). This parent writes no JSON, so `target_paths` and `may_create_paths` are empty and any JSON in either diff refuses.
- close check exit 0: every expected child type finished once per scope and source, none open, no cancelled/invalidated/rejected child counted as done, every finished child has non-empty claimed_by and maker_run and a review verdict accept by a non-maker (review.by equal to claimed_by or maker_run refuses), UNIT-FINAL100 finished strictly last by done_at instants with timezone parsing (missing/banana done_at refuses); every child scope.video/scope.unit equals the parent's, every beat child scope.scene equals that beat's scene_id in unit beats[] and is in the recomputed PDF scene list, singleton scope.scene/scope.beat empty, superseded CANCELLED/INVALIDATED groups ignored only when a finished same type+scope replacement exists, and scene/beat child scope id sets equal the ids the checker recomputes from the pinned PDF scene list and unit beats[] (a PDF with no `scene: <id>` lines fails closed; a wrong-scope child refuses), terminal strictly last, no review by maker_run
- approval check exit 0: stage 100, locked true, hadi_ref present, approval_sha == /unit/approval/sha == the pre-stamp live commit sha UNIT-FINAL100 approved, written by UNIT-FINAL100 only
- approval-content exit 0: live unit file equals the file at commit approval_sha outside /unit/approval (content changed after approval, or a non-commit approval_sha, refuses); this deliverable is kind input_proof on <unit_file>, outside target_files (parent writes no JSON), exempt from the commit-touches check
- hq note passes asset_checks note --instance and instance_checks note: approval_sha exactly once and equal to the unit /unit/approval/sha (banana refuses), result at least 3 distinct words
- approval and approval-content bind the approved sha from the terminal child's unit-approval --sha (never a searched eq deliverable string) and require the exact approval record: integer stage 100, score 100, FINAL log entry, format-checked hadi_ref, no extra keys, strict duplicate-key JSON
- close parses instance front matter and unit JSON strictly, normalises reviewer/maker identity past zero-width characters, requires string claimed_by/maker_run/review.by and exact scope key sets per child kind (extra segment/banana scope keys refuse)
- close binds each finished child to its minted contract: source pins naming real inputs, depends_on_instances matching the step 3 order, non-empty target_files, claimed_at not after done_at, no future done_at
- approval-content compares live and approved content type-sensitively under the strict parser (flag true vs approved flag 1 refuses)
- submit note strict known-key format with --no-failed --exact-keys (FAILED/negated/banana results and heading/table/checkbox approval_sha duplicates, extra banana and status FAILED refuse)

## 5. Report + git stamp
Subject: `<instance_id> unit JSON complete`
Trailers: `Job-Type: UNIT-JSON@v10` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A child REJECTED: jobs.py review mints `<child>-R` for a different worker (same parent, type, scope); dependents keep waiting on the redo. A child ESCALATED: this parent stays HELD with held_on naming that child; OPS-QUEUE-REPAIR diagnoses it, the replacement is minted with the same parent/type/scope and OPS-INSTANCE-CREATE re-points every unclaimed dependent's depends_on_instances in one fan-out commit; the composite never closes around a hole.
- A source sha changes (PDF, registry or standards): OPS-INSTANCE-CREATE invalidates the dependent children transitively (jobs.py invalidate) and re-mints them on the new source with the same type+scope; this parent stays HELD and the close ignores the superseded dead groups once the replacements finish.
- Final PDF text layer has no `scene: <scene_id>` scene-list lines, or beats[] ids are empty/duplicated: do not mint from resolve counts; HELD naming the missing scene list or beat ids, PDF-FINAL100/BEAT-CREATE owns the fix.
