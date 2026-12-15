---
type_id: UNIT-AUDIO-FEEL
title: "Set the unit's pauses by ear for rhythm"
group: json
subgroup: audio-line
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "audio-line", "unit", "atomic", "ear", "transcript-ready"]
ready_when: "BEAT-AUDIO-LINK instances DONE at source sha for every speech beat of the unit, AND `python3 plans/core/jobs/audio_checks.py ready-unit <unit_file> --silent-ok <silent_beats>` exits 0 at claim, AND the audio standards carry pause_after_range_s (A12)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "a speech beat without a linked take (ready-unit refuses); the unit render is longer than 3 min (mint one instance per seam range, target_paths limited to those beats); pause range standard missing (STOP)"
inputs: ["unit file @sha with every speech take linked (its current pause_after_s values are the starting plan)", "take files under the video config take_root", "audio standards (A2 pauses are JSON values, A12 pause range)", "the unit's locked transcript @sha (meaning and emphasis)"]
output: "pause_after_s on every non-last beat inside the A12 range, tuned by ear; a listen record (render=/tmp/<instance_id>/unit.wav, its sha, duration; one seam verdict per non-last beat with old/new/why naming what was heard)"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker listens once start to end"
review_method: "every deliverable exits 0; a non-maker re-renders with the recorded command, plays it start to end, judges every changed seam's why as a real audible reason (too soon, drags, emphasis) — three distinct words are only the machine floor, 'alpha beta gamma' is a review REJECT — writes one line per wrong-feeling pause into the review evidence (jobs.py review --evidence) and passes at most 1 note per 10 beats"
film_or_system: film
skills_to_load: ["spoken_audio"]
standards_groups: ["audio", "transcript"]
instance_fill: ["scope.unit", "source=[<unit_file> @sha, <transcript_file> @sha]", "target_files=[<unit_file>, <listen_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[/unit/beats/<i>/audio/pause_after_s for every beat index except the last, listed explicitly at mint]", "may_create_paths=[the same list (first pause_after_s keys)]", "resolve={video_config, unit_file, take_root=video config take_root, transcript_file, listen_record=plans/job_instances/<instance_id>.listen.json, pause_min=standards.audio.pause_after_range_s[0] (A12), pause_max=standards.audio.pause_after_range_s[1] (A12), silent_beats=beat ids silent by the approved unit PDF (comma list, may be empty), lead_inbox}"]
info_flow: "assets->JSON"
compartment: unit
deliverables: [{"kind": "json_path", "path": "<unit_file>#/unit/beats/*/audio/pause_after_s", "check": "bash -c \"python3 plans/core/jobs/audio_checks.py render <unit_file> --take-root <take_root> --out /tmp/<instance_id>/unit.wav && test \\\"\\$(jq -r .render <listen_record>)\\\" = /tmp/<instance_id>/unit.wav && test \\\"\\$(jq -r .render_sha256 <listen_record>)\\\" = \\\"\\$(sha256sum /tmp/<instance_id>/unit.wav | cut -d' ' -f1)\\\" && python3 plans/core/jobs/audio_checks.py pauses /tmp/<instance_id>/before/<unit_file> <unit_file> --min <pause_min> --max <pause_max> --listen <listen_record>\""}, {"kind": "json_path", "path": "<unit_file>", "check": "python3 plans/core/compartments/check_all.py --config <video_config>"}, {"kind": "json_path", "path": "<unit_file>#/unit/beats/*/audio/pause_after_s", "check": "python3 plans/core/jobs/jobs.py check <instance_id> --changed <unit_file>,<listen_record>,plans/job_instances/<instance_id>.md,plans/hq/<lead_inbox>/<instance_id>-submit.md --before-dir /tmp/<instance_id>/before --after-dir /tmp/<instance_id>/after"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "bash -c \"python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require seams_changed,seams_kept,render_sha256,result --words result:3 && grep -Fxq \\\"seams_changed: \\$(jq '[.seams[]|select(.verdict==\\\"changed\\\")]|length' <listen_record>)\\\" plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -Fxq \\\"seams_kept: \\$(jq '[.seams[]|select(.verdict==\\\"kept\\\")]|length' <listen_record>)\\\" plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -Fxq \\\"render_sha256: \\$(jq -r .render_sha256 <listen_record>)\\\" plans/hq/<lead_inbox>/<instance_id>-submit.md\""}]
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

# UNIT-AUDIO-FEEL — Set the unit's pauses by ear for rhythm

## 1. Start
Tune silence between beats so the unit breathes like speech, without visuals. Only pause values change.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. <transcript_file> at its source sha (meaning and emphasis)
2. Hadi's pacing notes: `grep -rliE 'pause|rhythm' plans/context` at head
3. current pause_after_s values in <unit_file> at its source sha

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Ready + snapshot (1 min): ready-unit from ready_when (non-zero → `lifecycle: HELD` on the unlinked beat); `install -D <unit_file> /tmp/<instance_id>/before/<unit_file>`.
3. Render (1 min): `python3 plans/core/jobs/audio_checks.py render <unit_file> --take-root <take_root> --out /tmp/<instance_id>/unit.wav`.
4. Listen straight through (3 min; a render over 3 min is a do_not_pick case).
5. Change pause_after_s where a beat lands too soon or drags, inside [pause_min, pause_max], last beat none; write <listen_record> seam by seam: changed with old/new/why (at least three distinct words naming what was heard — too soon, drags, emphasis; distinct words alone are not a reason, the non-maker judges the why), or kept (2 min).
6. Re-render with the same command, listen to the changed seams, copy render/render_sha256/render_dur_s from its printed line into <listen_record>; `install -D <unit_file> /tmp/<instance_id>/after/<unit_file>`; run every check; write the note (1 min).
7. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- audio_checks pauses exit 0 after re-rendering this unit to /tmp/<instance_id>/unit.wav in the same check: listen render equals that exact path and its recorded sha equals the re-rendered file's sha (an unrelated wav whose sha matches itself refuses), every non-last pause present, numeric and inside the A12 range, last beat carries no pause_after_s key at all (including 0), nothing but pause_after_s changed, listen seams match the real before/after values, every changed seam has a why of at least three distinct words (a repeated word does not count; reviewer judgment decides whether the why is a real reason)
- a no-change job passes only with every seam recorded listened-and-kept
- check_all.py exit 0
- jobs.py check exit 0 with the before/after snapshots
- inbox note seams_changed/seams_kept/render_sha256 equal the listen record's recomputed counts and sha (999/999/deadbeef refuses) (seams_changed, seams_kept and render_sha256 each exactly once in the note; duplicate contradictory keys refuse)

## 5. Report + git stamp
Subject: `<instance_id> tune pauses unit-NN`
Trailers: `Job-Type: UNIT-AUDIO-FEEL@v7` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- ready-unit refuses at claim: HELD on the BEAT-AUDIO-LINK instance of the unlinked beat.
