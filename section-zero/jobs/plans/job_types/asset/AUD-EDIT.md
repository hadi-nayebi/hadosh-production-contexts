---
type_id: AUD-EDIT
title: "Edit one audio asset: trim, bar-edit/loop (music only), loudness-match"
group: asset
subgroup: audio
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "audio", "edit"]
ready_when: "producer instance DONE at source sha for the kind — AUD-VOICE-TAKE (voice) | AUD-MUSIC-FIND (music) | AUD-SFX-FIND (sfx) — AND ASSET-PLAN row naming the edit brief (operations, target duration) AND audio standards carry the kind's bounds; a brief with no source file at sha is NOT ready"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "source sha mismatched; kind bounds standard missing (STOP at mint, D2); loop requested for kind voice (A2 forbids — re-mint as retake, never loop a voice take); ducking baked into a music edit (A2: ducking is a JSON/mix decision)"
inputs: ["source audio file @sha from the kind's producer", "ASSET-PLAN edit brief row", "audio + structure standards (A2, A4, A5, A6, A8, S1, S2)"]
output: "output_file edited per brief + edit_record JSON {kind, input_sha256, output_sha256, duration_before, duration_after, delta_flag, operations[], ffmpeg_cmd, lead_s, tail_s, dependents[]} where delta_flag is computed against the standards threshold, never asserted"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "every deliverable command exits 0; non-maker replays ffmpeg_cmd from the record and confirms output sha/duration, and re-runs planted refusals (hot output, delta lie, voice loop, swapped output)"
film_or_system: film
skills_to_load: []
standards_groups: ["audio", "structure"]
instance_fill: ["scope.asset", "source=[<source_file> @sha, <asset_plan> @sha]", "target_files=[<output_file>, <edit_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={audio_kind=voice|music|sfx from plan row, source_file, source_sha256, output_file, edit_record, lufs_min, lufs_max, tp_max (kind bounds: voice=standards.audio.take_lufs/take_tp_max, music/sfx=found_audio_lufs/found_audio_tp_max), audio_min_mean_db=standards.audio.audio_min_mean_db, dur_min_s, dur_max_s (brief target duration \u00b1 tolerance named at mint; sfx also <= standards.audio.sfx_max_seconds, music >= standards.audio.music_min_seconds), delta_threshold_s=standards.audio.delta_threshold_s, dur_tol_s (named at mint), lead_inbox}"]
info_flow: "assets->assets"
compartment: beat
deliverables: [{"kind": "file", "path": "<output_file>", "check": "python3 plans/core/jobs/asset_checks.py loudness <output_file> --lufs-min <lufs_min> --lufs-max <lufs_max> --tp-max <tp_max>"}, {"kind": "file", "path": "<output_file>", "check": "python3 plans/core/jobs/asset_checks.py signal <output_file> --min-db <audio_min_mean_db>"}, {"kind": "file", "path": "<output_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <output_file> --min <dur_min_s> --max <dur_max_s>"}, {"kind": "file", "path": "<edit_record>", "check": "jq -e --arg src <source_sha256> --argjson thr <delta_threshold_s> --argjson dmin <dur_min_s> --argjson dmax <dur_max_s> '(.kind|IN(\"voice\",\"music\",\"sfx\")) and (.input_sha256==$src) and (((.duration_after-.duration_before)|fabs) as $d | ($d<=$thr or .delta_flag==true) and (.delta_flag==($d>$thr))) and (.duration_after>=$dmin and .duration_after<=$dmax) and (.kind!=\"voice\" or (.operations|index(\"loop\")|not)) and (.operations|type==\"array\" and length>0) and (.lead_s>=0 and .tail_s>=0 and (.lead_s+.tail_s)<=.duration_after) and (.ffmpeg_cmd|startswith(\"ffmpeg \")) and (.kind!=\"voice\" or ((.dependents|length)>=2 and any(.dependents[];test(\"ONSETS\")) and any(.dependents[];test(\"AUDIO-LINK\"))))' <edit_record>"}, {"kind": "file", "path": "<edit_record>", "check": "bash -c \"test \\\"$(sha256sum <output_file> | cut -d' ' -f1)\\\" = \\\"$(jq -r .output_sha256 <edit_record>)\\\"\""}, {"kind": "file", "path": "<edit_record>", "check": "bash -c \"test \\\"$(sha256sum <source_file>|cut -d' ' -f1)\\\" = \\\"$(jq -r .input_sha256 <edit_record>)\\\" && awk -v a=$(ffprobe -v error -show_entries format=duration -of csv=p=0 <source_file>) -v b=$(jq -r .duration_before <edit_record>) -v c=$(ffprobe -v error -show_entries format=duration -of csv=p=0 <output_file>) -v d=$(jq -r .duration_after <edit_record>) -v tol=<dur_tol_s> 'BEGIN{exit !((a-b<tol&&b-a<tol)&&(c-d<tol&&d-c<tol))}'\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3,next:3"}]
hadi_verdict: false
git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default
written_by: Noema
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

# AUD-EDIT — Edit one audio asset: trim, bar-edit/loop (music only), loudness-match

## 1. Start
One audio asset edited per brief, parameterised by kind. D4 decided: compartment is beat; music edits are HELD held_on AUD-EDIT-MUSIC split type (plan job) — beat-for-music never ships silently, and no instance compartment override is claimed. AUD-EAR-VERDICT retake is a trigger for a voice edit, named in the instance objective. delta_threshold_s (and voice take bounds, D2) must exist as standards keys before mint; music/sfx bounds already exist (A5/A6/A10/A11).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. edit brief row (operations, targets)
2. source record/provenance
3. audio+structure standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check (CLAIMABLE, unclaimed, sources present at sha, not FROZEN) → python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>; loser (claimed_by != self at fresh head) takes other work. Then verify sha256sum <source_file> == <source_sha256> and kind fixed at claim.
2. Edit (4 min): per kind — voice: trim only, loop forbidden (A2), trimmed silence written back as lead_s/tail_s in the record (S1); music: bar-edit/loop at recorded bar points, ducking never baked; sfx: trim to <= sfx_max_seconds. Loudness-match to the kind bounds. Record every operation + the exact ffmpeg_cmd, duration_before/after measured, delta_flag computed vs <delta_threshold_s>.
3. Check, fan-out + seal (2 min): re-measure sealed output (loudness/peak/duration/sha), run every deliverable check and the planted refusals; voice edit invalidates that beat's AUD-WORD-ONSETS + BEAT-AUDIO-LINK instances (jobs.py invalidate <id> --reason source-sha-changed, listed in edit_record dependents[]); seal; readback recomputing sha/duration of fetched output; note.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- loudness, signal and duration inside kind/mint bounds (hot or silent output refuses)
- edit_record jq: kind valid, input sha tied, delta_flag computed not asserted, duration_after in bounds, voice loop refused, lead_s/tail_s >= 0, ffmpeg_cmd recorded
- output_sha256 tied to the real output file (swapped output refuses)

## 5. Report + git stamp
Subject: `<instance_id> audio edit <scope.asset>`
Trailers: `Job-Type: AUD-EDIT@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Kind bounds or delta_threshold_s standard missing: HELD held_on the standards-keys job (D2), never invent bounds.
