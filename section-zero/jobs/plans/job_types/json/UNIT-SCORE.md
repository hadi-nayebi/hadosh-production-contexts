---
type_id: UNIT-SCORE
title: "Score one live unit out of 100, blind, and turn gaps into child jobs"
group: json
subgroup: unit-readiness
version: 8
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["json", "unit", "score", "review", "blind"]
ready_when: "every visual/choreo/sync child of the unit's UNIT-JSON is DONE (instance_checks.py close <unit_json_instance> --expect-types <unit_json_children> exits 0) AND a JSON-CHECK DONE on the unit file sha that is on the live branch (pinned in source) AND runtime_s at most 180 (longer units are minted per segment) AND the comparison reference pinned as <name>@<sha> and the player origin pinned as https://<host> in resolve.player_origin, both by VIDEO-CREATE"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "scorer claimed any JSON-writing instance on this unit (instance_checks not-maker --unit <unit_id> refuses at claim); a UNIT-SCORE already live or DONE for this scope.video, scope.unit and resolve.sha (one-open --key scope.video,scope.unit,resolve.sha refuses); the JSON-CHECK sha differs from the live sha (sha-match refuses)"
inputs: ["live unit at the live sha (player link on the pinned resolve.player_origin carrying the sha as an exact path segment or exact query value) with runtime_s and player_origin recorded in resolve", "JSON-CHECK instance DONE on that sha", "the unit's final PDF @sha", "video + unit standards{} @sha", "the comparison reference <name>@<sha> and player origin pinned by VIDEO-CREATE (the cut the film must not fall below); previous score files are NOT inputs and must not be opened"]
output: "<unit_dir>/json_score_<sha>.md in the strict score format: sha, stage (stamp80|final100), reference <name>@<sha>, player link on the pinned player_origin carrying the sha as an exact path segment or exact query value (a substring of a longer token or a #fragment refuses), watched_s at least runtime_s and at most 180, previous_scores blind declaration naming by relative path every other json_score_*.md under the unit dir recursively, case-insensitively (or none), four group subscores, the stated equal weights, below_reference stretches, score = rounded mean (capped 79 when any stretch is below the reference OR any group is under the per-group floor 70), and either `gaps: none` (stamp80 score 80+, final100 score 99+, every group at or above 70; final100 under 99 must mint gap children toward UNIT-FINAL100) or one line per gap naming the beat/scene id, a defect of at least 4 distinct words, a resolvable citation and the atomic producing fixing type by identity (front matter type_id equals the named type, no duplicate keys, builder lane, never reporting/routing/lead types such as TLDR-NOEMA/UNIT-STAMP80/UNIT-FINAL100/VIDEO-CREATE); duplicate (id, fixing type) pairs refuse whatever the citation, as do duplicate (id, citation, fixing type) triples"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/score_check.py <unit_dir>/json_score_<sha>.md --sha <sha> --unit <unit_file> --standards <standards_file> --catalog plans/job_types --reference <reference> --stage <stage> --runtime-s <runtime_s> --player-origin <player_origin> --pdf <final_pdf> --unit-dir <unit_dir> --unit-id <unit_id> exits 0 (watched_s >= runtime_s, player on the pinned origin with the sha as an exact path segment or query value, per-group floor 70 under gaps none, duplicate (id, fixing type) refused; unit/standards JSON duplicate keys refuse, unit file bound to --unit-id with non-empty string beat/scene ids, each standards group carrying only its T/A/V/S ids, duplicated player query keys refuse, H citations name non-empty feedback files, fixing type proven producing by identity); defect truth is reviewer-judged, not checker-proven: the checker proves only defect shape (at least 4 distinct words, resolvable citation, atomic fixing type), so a gibberish defect can pass it; then the lead of the other team (not the scorer's lead) re-watches one stretch blind, scores its group and samples the gap lines for defect truth; a divergence over 10 points on that group, or a sampled gap defect that is not real, → REJECTED and a -R redo for a different scorer"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "audio", "visual", "structure"]
instance_fill: ["scope.video, scope.unit", "source=[unit file @live sha, JSON-CHECK instance id + sha, final PDF @sha, standards @sha, reference <name>@<sha>, player_origin]", "target_files=[<unit_dir>/json_score_<sha>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[] (markdown only)", "may_create_paths=[]", "resolve={unit_id, unit_dir, sha, unit_file, standards_file, reference, stage, final_pdf, lead_inbox, runtime_s, player_origin (https://<host> pinned by VIDEO-CREATE), unit_json_instance, unit_json_children}"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/json_score_<sha>.md", "check": "python3 plans/core/jobs/score_check.py <unit_dir>/json_score_<sha>.md --sha <sha> --unit <unit_file> --standards <standards_file> --catalog plans/job_types --reference <reference> --stage <stage> --runtime-s <runtime_s> --player-origin <player_origin> --pdf <final_pdf> --unit-dir <unit_dir> --unit-id <unit_id>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/score_check.py note <unit_dir>/json_score_<sha>.md plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id>"}]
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
Blind like the PDF fresh check: the scorer sees only the live unit at the pinned sha, the final PDF, the standards and the reference — never a previous score, a target or the maker's notes. Previous json_score_*.md files in the unit dir are named in previous_scores (score_check verifies the declaration against the directory) and must not be opened. Watch the live link on a phone-size window, not a clip.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the final PDF for the unit (what each scene and beat should do; page numbers are citations)
2. standards groups transcript (T*), audio (A*), visual (V*), structure (S*) — every standard citation must be one of these ids
3. the live player on the pinned player_origin at the exact sha and the comparison reference

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim guards (1 min): `instance_checks.py not-maker <claimed_by> --unit <unit_id> --json-only`, `instance_checks.py one-open <instance_id> --key scope.video,scope.unit,resolve.sha`, `instance_checks.py sha-match <JSON-CHECK id> --sha <sha>` and `instance_checks.py close <unit_json_instance> --expect-types <unit_json_children>` each exit 0; runtime_s in resolve is 1..180 and player_origin in resolve is a pinned https://<host> origin; any non-zero → release the claim (CANCELLED with the guard output).
3. Watch the unit once straight through, phone-size, for runtime_s (≤3 min); record player (link on the pinned player_origin carrying <sha> as an exact path segment or exact query value; any other https host, a sha that is only a substring of a longer token, or a sha only in a #fragment refuses), watched_s (at least runtime_s: a shorter watch refuses) and previous_scores in the score file and player/sha/watched_s/result in the note (3 min).
4. Score each group 0–100 against the PDF and its standards (transcript T*, audio A* such as A2 one take per beat, visual V* such as V2 real 3D, structure S* such as S3); stage is stamp80 or final100, reference is <name>@<sha>; list every stretch below the reference under below_reference; score = rounded mean of the four (equal weights 25), capped at 79 when below_reference is not none or any group is under the per-group floor 70 (a collapsed group cannot hide inside the mean: 100/100/100/20 is 79 with gaps, never 80 with none) (2 min).
5. Write the gaps (2 min): `gaps: none` only at the stage floor (stamp80: score 80+; final100: score 99+) with every group at or above floor 70, otherwise `gaps: N` and N lines `- <beat or scene id> | <defect, at least 4 distinct words> | [<S/T/A/V id> | H:<feedback file> | P:<page>] | <atomic producing type by identity, never UNIT-SCORE/TLDR-NOEMA/UNIT-STAMP80/UNIT-FINAL100/VIDEO-CREATE or ops/review/system/tldr/delivery/ab>`; no duplicate (id, fixing type) pair under any citation and no duplicate (id, citation, fixing type) triple (one fixing child per beat/scene and type); every below_reference id gets a gap line; run score_check until exit 0; defect truth is reviewer-judged (the other-team re-watch samples gap lines), the checker proves defect shape only.
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- The submit commit touches exactly `target_files` plus this instance's own job file; it writes markdown only, so `target_paths` and `may_create_paths` are empty and any JSON in the diff refuses.
- score_check exit 0 with --runtime-s, --player-origin and --unit-id from resolve: exact sha, enumerated stage, reference <name>@<sha>, player link on the pinned player_origin carrying the sha as an exact path segment or exact query value (substring/fragment refuses), runtime_s <= watched_s <= 180, previous_scores declaration matching the unit dir; four integer subscores; stated weights; score equals the mean capped at 79 by below_reference or any group under floor 70; gaps none only at stamp80 80+ / final100 99+ with every group >= 70, gaps present below that stage floor; every gap id exists, defect at least 4 distinct words, no duplicate (id, fixing type) pair or triple, every citation resolves, every fixing type is an atomic producing type by identity in the catalog (strict front matter, type_id equals the named type, builder lane; UNIT-SCORE/TLDR-NOEMA/UNIT-STAMP80/UNIT-FINAL100/VIDEO-CREATE and ops/review/system/tldr/delivery/ab refuse), --unit-dir is an existing directory and --pdf exists with pages, unit/standards JSON has no duplicate keys, unit file id equals --unit-id with non-empty string beat/scene ids, each standards group carries only its T/A/V/S ids and citations resolve in their own group, H citations name non-empty feedback files, below_reference ids distinct, player link has no duplicated query keys or dot-segment path, previous_scores names every json_score_*.md under the unit dir recursively and case-insensitively
- claim guards passed: scorer is not a maker on this unit; one score per video+unit+sha; JSON-CHECK ran on this sha; UNIT-JSON children DONE (close check)
- hq note passes score_check note cross-check with the exact key set (instance, player, sha, watched_s, result, optionally score/stage/gaps; unknown or decorated-contradictory keys refuse, markdown decoration is stripped before matching) --instance with player/sha/watched_s equal to the score file, score/stage/gaps binding to it, and a result of at least 3 distinct words carrying no failure/negation
- defect truth is reviewer-judged, not checker-proven: the other-team re-watch samples gap lines as well as scoring a group

## 5. Report + git stamp
Subject: `<instance_id> unit scored`
Trailers: `Job-Type: UNIT-SCORE@v8` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Score with gap lines (below the stage floor): OPS-INSTANCE-CREATE mints one child per gap line with parent_instance = this score; after they land, a new JSON-CHECK and UNIT-SCORE run on the new sha (never a re-score of the same sha).
- Unit runtime over 180 s or the reference or player_origin not pinned: do not start; HELD naming the missing segment split, reference or player origin.
- Stage-aware routing: stamp80 score 80+ gaps none -> UNIT-STAMP80 claimable; final100 score 99+ gaps none -> UNIT-FINAL100 claimable; any score with gap lines (stamp80 under 80, final100 80..98 included) mints one child per gap and re-scores after they land — final100 with gaps never routes to a stamp.
