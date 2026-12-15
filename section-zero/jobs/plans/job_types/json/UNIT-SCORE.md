---
type_id: UNIT-SCORE
title: "Score one live unit out of 100, blind, and turn gaps into child jobs"
group: json
subgroup: unit-readiness
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["json", "unit", "score", "review", "blind"]
ready_when: "every visual/choreo/sync child of the unit's UNIT-JSON is DONE AND a JSON-CHECK DONE on the unit file sha that is on the live branch (pinned in source) AND the unit runtime is at most 180 s (longer units are minted per segment)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "scorer claimed any JSON-writing instance on this unit (instance_checks not-maker refuses at claim); a UNIT-SCORE already live or DONE for this unit and source sha (one-open refuses); the JSON-CHECK sha differs from the live sha (sha-match refuses)"
inputs: ["live unit at the live sha (player link) with runtime_s recorded in the instance", "JSON-CHECK instance DONE on that sha", "the unit's final PDF @sha", "video + unit standards{} @sha", "the comparison reference @sha (the cut the film must not fall below)"]
output: "<unit_dir>/json_score_<sha>.md in the strict score format: sha, stage, reference, four group subscores, the stated equal weights, below_reference stretches, score = rounded mean (capped 79 when any stretch is below the reference), and either `gaps: none` (score 80+) or one line per gap naming the beat/scene id, defect, a resolvable citation and the atomic fixing type"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/score_check.py <unit_dir>/json_score_<sha>.md --sha <sha> --unit <unit_file> --standards <standards_file> --catalog plans/job_types --reference <reference> --stage <stage> --pdf <final_pdf> --unit-dir <unit_dir> exits 0; then the lead of the other team (not the scorer's lead) re-watches one stretch blind and scores its group; a divergence over 10 points on that group → REJECTED and a -R redo for a different scorer"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "audio", "visual", "structure"]
instance_fill: ["scope.unit", "runtime_s (from the unit's beat audio at the live sha)", "source=[unit file @live sha, JSON-CHECK instance id + sha, final PDF @sha, standards @sha, reference @sha]", "target_files=[<unit_dir>/json_score_<sha>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[] (markdown only)", "may_create_paths=[]", "resolve={unit_dir, sha, unit_file, standards_file, reference, stage, final_pdf, lead_inbox}"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/json_score_<sha>.md", "check": "python3 plans/core/jobs/score_check.py <unit_dir>/json_score_<sha>.md --sha <sha> --unit <unit_file> --standards <standards_file> --catalog plans/job_types --reference <reference> --stage <stage> --pdf <final_pdf> --unit-dir <unit_dir>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# UNIT-SCORE — Score one live unit out of 100, blind, and turn gaps into child jobs

## 1. Start
Blind like the PDF fresh check: the scorer sees only the live unit at the pinned sha, the final PDF, the standards and the reference — never a previous score, a target or the maker's notes. Watch the live link on a phone-size window, not a clip.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the final PDF for the unit (what each scene and beat should do; page numbers are citations)
2. standards groups transcript (T*), audio (A*), visual (V*), structure (S*) — every standard citation must be one of these ids
3. the live player at the exact sha and the comparison reference

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim guards (1 min): `instance_checks.py not-maker <claimed_by> --unit <unit> --json-only`, `instance_checks.py one-open <instance_id> --key scope.unit,source` and `instance_checks.py sha-match <JSON-CHECK id> --sha <sha>` each exit 0; any non-zero → release the claim (CANCELLED with the guard output).
3. Watch the unit once straight through, phone-size, for runtime_s (≤3 min); record the player link and sha watched in the note (3 min).
4. Score each group 0–100 against the PDF and its standards (transcript T*, audio A* such as A2 one take per beat, visual V* such as V2 real 3D, structure S* such as S3); list every stretch below the reference under below_reference; score = rounded mean of the four (equal weights 25), capped at 79 when below_reference is not none (2 min).
5. Write the gaps (2 min): `gaps: none` only when the score is 80+, otherwise `gaps: N` and N lines `- <beat or scene id> | <defect> | [<S/T/A/V id> | H:<feedback file> | P:<page>] | <ATOMIC-TYPE>`; every below_reference id gets a gap line; run score_check until exit 0.
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- The submit commit touches exactly `target_files` plus this instance's own job file; it writes markdown only, so `target_paths` and `may_create_paths` are empty and any JSON in the diff refuses.
- score_check exit 0: exact sha, stage and reference; four integer subscores; stated weights; score equals the capped mean; gaps none only at 80+, gaps present below 80; every gap id exists, every citation resolves, every fixing type is atomic and in the catalog
- claim guards passed: scorer is not a maker on this unit; one score per unit and sha; JSON-CHECK ran on this sha
- hq note non-empty, naming the player link and sha watched

## 5. Report + git stamp
Subject: `<instance_id> unit scored`
Trailers: `Job-Type: UNIT-SCORE@v2` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Score 80 or more (no gaps by construction): readiness makes UNIT-STAMP80 claimable.
- Score below 80: OPS-INSTANCE-CREATE mints one child per gap line with parent_instance = this score; after they land, a new JSON-CHECK and UNIT-SCORE run on the new sha (never a re-score of the same sha).
- Unit runtime over 180 s or the reference not pinned: do not start; HELD naming the missing segment split or reference.
