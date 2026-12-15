---
type_id: BEAT-AUDIO-LINK
title: "Link one beat's voice take and word timings"
group: json
subgroup: audio-line
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]  # role; each lead's lanes.yaml maps roles to its own side chats
filter_tags: ["json", "audio-line", "beat", "atomic", "link", "transcript-ready"]
ready_when: "beat text filled AND voice take + word onsets registered (AUD-VOICE-TAKE, AUD-WORD-ONSETS)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "take not registered; final-run clone takes before Hadi calls the final run"
inputs: ["registered take (path, sha, duration)", "word onsets file"]
output: "beat.audio = {take, sha, duration_s, words[]} copied from the asset manifest"
estimated_minutes: 4
size_bucket: 5
kill_at_minutes: 10
reviewer: "non-maker"
review_method: "python3 plans/core/compartments/check_all.py --config <video_config> exits 0, then a non-maker confirms the take provenance names the current voice standard and records yes/no"
film_or_system: film
skills_to_load: []
standards_groups: ["audio", "structure"]
instance_fill: ["scope.unit", "scope.beat", "target_files=[unit-NN.json]", "target_paths=[/unit/beats/<i>/audio]", "source=[take @sha, onsets @sha]", "resolve={video config, unit file, video json, lead inbox, beat map list, and every index token}"]
info_flow: "assets->JSON"
compartment: beat
deliverables: [{kind: json_path, path: "<unit_file>#/unit/beats/<i>/audio", check: "python3 plans/core/compartments/check_all.py --config <video_config>"}, {kind: json_path, path: "<unit_file>#/unit/beats/<i>/audio", check: "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit_file> --before-dir $BEFORE_DIR --after-dir $AFTER_DIR"}, {kind: hq_note, path: "plans/hq/<lead_inbox>/<instance_id>-submit.md", check: "test -f plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
hadi_verdict: false
git_schema: {submit: {trailers_add: [Source-Sha], refuses: [manifest_sha_mismatch, missing_provenance, words_past_duration]}}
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
done_at: ""
own_minutes: ""
attempts: 0
---

# BEAT-AUDIO-LINK — Link one beat's voice take and word timings

## 1. Start
Point one beat at its registered voice take. Audio is the only stored time source, so this re-times everything anchored to the beat by calculation.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. asset manifest entry for the take
2. the beat in unit-NN.json
3. timing rules in COMPARTMENT_HIERARCHY.md (audio-only time)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Copy take path, sha, duration and word onsets from the manifest into beat.audio (2 min).
3. check_all.py: no word past take end, no overlap (1 min).
4. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- beat.audio.sha == manifest sha
- provenance gate: manifest entry carries take source, generator and sha; missing → refuse link
- voice identity matches the project audio standard for the current run stage (hard gate; ear verdict stays final-run only)
- every word onset inside [0, duration]
- check_all.py exit 0

## 5. Report + git stamp
Subject: `<instance_id> link take for <beat>`
Trailers: `Job-Type: BEAT-AUDIO-LINK@v2` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Take duration changed vs previous link: add a JSON-CHECK instance for every visual anchored to this beat (retake delta).
