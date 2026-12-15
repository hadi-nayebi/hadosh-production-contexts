---
type_id: AUD-MUSIC-FIND
title: "Find one licensed music track that fits the brief and the runtime"
group: asset
subgroup: audio
version: 10
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "audio", "music", "find"]
ready_when: "ASSET-PLAN instance DONE at the pinned plan sha with a row medium audio, role music for scope.asset AND audio standards carry the music brief (mood, ducking, loudness) and music_min_seconds and music_max_seconds (the runtime-derived maximum; a missing maximum is a missing standard)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "no music brief in standards (STOP, missing standard); a registered approved track already fills this row"
inputs: ["asset plan row", "audio standards{}", "target length from the video runtime: music_min_seconds..music_max_seconds"]
output: "one audio-only track file under the asset folder plus a provenance file (source URL, author, licence name and URL, licence_proof and fit each at least 4 distinct words, duration_s matching the measured track duration) and a candidates file recording the three searched candidates (two rejected with reasons, one chosen whose source equals the provenance source_url)"
estimated_minutes: 12
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "every deliverable command exits 0 (audio-only streams video 0/audio 1/other 0, duration between music_min_seconds and music_max_seconds, signal, loudness, provenance with licence allow-list, host and duration_s compared with the measured track, provenance fit and licence_proof each at least 4 distinct words, candidates two distinct rejects plus one chosen tied to the provenance source_url, note asset bound to the plan row, note source_host bound to the provenance source_url host and note fit bound to the provenance fit); then a non-maker opens licence_url and confirms it permits this use, and judges fit to the plan row's mood; licence unclear = REJECTED. Reviewer-only, not checker-bound to the download: source_url host and author (the reviewer opens source_url and confirms the host is the actual download source and the author matches that page; a mismatch is REJECTED), fit quality beyond the word bound and the note/provenance tie, and ducking under voice (no voice mix exists in this job, so ducking is named reviewer-only here and is measured only at the mix, never claimed as proven by these checks)."
film_or_system: film
skills_to_load: []
standards_groups: ["audio", "structure"]
instance_fill: ["scope.asset", "target_files=[<track_file>, <provenance_file>, <candidates_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={asset_id=<plan row asset id for scope.asset>, track_file=<video assets dir>/audio/music/<asset_id>.<ext>, provenance_file=<video assets dir>/audio/music/<asset_id>.provenance.yaml, candidates_file=<video assets dir>/audio/music/<asset_id>.candidates.md, music_min_seconds=standards.audio.music_min_seconds, music_max_seconds=standards.audio.music_max_seconds, found_provenance_keys=standards.structure.found_provenance_keys, audio_min_mean_db=standards.audio.audio_min_mean_db, licence_allow=standards.structure.licence_allow, found_lufs_min=standards.audio.found_audio_lufs[0], found_lufs_max=standards.audio.found_audio_lufs[1], found_audio_tp_max=standards.audio.found_audio_tp_max, lead_inbox}"]
info_flow: "PDF->assets"
compartment: video
deliverables: [{"kind": "file", "path": "<track_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <track_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py streams <track_file> --video 0 --audio 1 --other 0 && python3 plans/core/jobs/asset_checks.py audio-ext <track_file>; fi\""}, {"kind": "file", "path": "<track_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <track_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py duration <track_file> --min <music_min_seconds> --max <music_max_seconds>; fi\""}, {"kind": "file", "path": "<track_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <track_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py signal <track_file> --min-db <audio_min_mean_db>; fi\""}, {"kind": "file", "path": "<track_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <track_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py loudness <track_file> --lufs-min <found_lufs_min> --lufs-max <found_lufs_max> --tp-max <found_audio_tp_max>; fi\""}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <track_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py provenance <provenance_file> --require <found_provenance_keys> --licences <licence_allow> --track <track_file> && python3 plans/core/jobs/asset_checks.py provenance-strict <provenance_file> --require <found_provenance_keys> --licences <licence_allow>; fi\""}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <track_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py min-words <provenance_file> --words fit:4,licence_proof:4; fi\""}, {"kind": "file", "path": "<candidates_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then python3 plans/core/jobs/asset_checks.py candidates <candidates_file> --min 3 --no-chosen; else python3 plans/core/jobs/asset_checks.py candidates <candidates_file> --min 2 --chosen-source-from <provenance_file>; fi\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require asset,result,next --words result:3 --equal 'asset=<asset_id>' && test ! -e <track_file> && test ! -e <provenance_file>; else test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require asset,source_host,fit,result --words fit:4,result:3 --equal 'asset=<asset_id>' --source-host-from <provenance_file> --fit-from <provenance_file>; fi\""}]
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

# AUD-MUSIC-FIND — Find one licensed music track that fits the brief and the runtime

## 1. Start
One music track carries the video, ducked under voice. A track without a verifiable licence never enters the repo.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the audio standards group (mood, loudness about -23 LUFS, ducking named reviewer-only, music_min_seconds..music_max_seconds)
2. the asset plan row's asset id, role and cite

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Search licensed libraries for 3 candidates matching mood and a length between music_min_seconds and music_max_seconds; record each in the candidates file as `candidate: <id> | source: <url> | reject: <reason, 3+ words>` for the two not picked (5 min).
3. Pick one inside that length (a track over music_max_seconds refuses: choose a shorter track, never submit the overlong one for a later trim); download; write provenance with licence URL, duration_s from the measured track, and fit and licence_proof each at least 4 distinct words; add the `chosen: <id> | source: <provenance source_url> | fit: <reason>` line to the candidates file; the submit note's fit copies the provenance fit (3 min).
4. Run the checks (audio-only streams first: a renamed video must refuse); hand to ASSET-REGISTER (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- track is audio-only and extension-true: streams video 0, audio 1, other 0 plus audio-ext codec matches extension (mp3 bytes named .wav refuse; a renamed video refuses)
- length between music_min_seconds and music_max_seconds (asserted, not printed)
- provenance carries every found_provenance_keys value: licence name, URL and proof, author, source, fit; duration_s compared with the measured track duration by provenance --track; fit and licence_proof each at least 4 distinct words (min-words), not presence-only
- candidates file proves the three-candidate search: two distinct rejected candidates with reasons plus exactly one chosen whose source equals the provenance source_url (candidates --min 2 --chosen-source-from)
- note asset equals the plan row asset_id, note source_host equals the provenance source_url host and note fit equals the provenance fit (note --equal / --source-host-from / --fit-from), not merely present
- source_url host, author, fit quality and ducking under voice are reviewer-only, not checker-proven
- integrated loudness and true peak inside the found-audio standards
- FAILED no-candidate seals through its own list: all eight deliverables branch on lifecycle FAILED — 1-6 require track and provenance absent, 7 is candidates --min 3 --no-chosen, 8 is a note binding asset/result/next with no provenance bindings (source_host/fit-from would demand the absent provenance); licence is provenance-strict (cc-by 999.0 refuses), not shape-only provenance

## 5. Report + git stamp
Subject: `<instance_id> music track found`
Trailers: `Job-Type: AUD-MUSIC-FIND@v10` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- No candidate with a clear licence in the time box: `lifecycle: FAILED` with cause no-candidate, never a doubtful track and never SUBMITTED without one; seal only the candidates file (three distinct `candidate:` reject lines, no chosen line) and a lead note carrying asset, result and next with no source_host/fit provenance bindings, and no track or provenance file present — all eight deliverables branch on lifecycle FAILED, so the failure seals through its own list; the lead re-plans the row.
