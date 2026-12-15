---
type_id: AUD-SFX-FIND
title: "Find one licensed sound effect for one planned cue"
group: asset
subgroup: audio
version: 11
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "audio", "sfx", "find"]
ready_when: "ASSET-PLAN instance DONE at the pinned plan sha with a row medium audio, role sfx citing beat and anchor word AND audio standards carry sfx_min_seconds, sfx_max_seconds, sfx_leading_silence_max_s, sfx_trailing_silence_max_s, sfx_internal_silence_max_s, sfx_internal_silence_total_max_s and sfx_onset_below_peak_db AND structure standards carry found_provenance_keys and licence_allow (found_provenance_keys is structure, not audio)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "standard missing (STOP); a registered approved sfx already fills this row (reuse); the cue is not cited to a beat; a second sfx cue already fills this beat under the sparse-cues standard (STOP, re-plan)"
inputs: ["asset plan row", "audio standards{}", "structure standards{}"]
output: "one audio-only short sfx file (leading and trailing silence trimmed to the standards bounds and no internal silence span over sfx_internal_silence_max_s and summed internal silence at most sfx_internal_silence_total_max_s, onset measured relative to the cue peak) plus provenance (source, author, licence name/URL/proof, fit and licence_proof each at least 4 distinct alphabetic words, asset_id, beat, anchor, sfx_sha full sha256 of the delivered file) and a candidates file (two rejected with reasons, one chosen whose source equals provenance source_url) under the video assets folder; the beat link itself is a JSON job, not this one"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "every deliverable command exits 0 (audio-only streams video 0/audio 1/other 0 plus audio-ext, duration, signal, leading-silence, trailing-silence and internal-silence relative to the cue peak with summed internal spans bounded by sfx_internal_silence_total_max_s (click + gap + cue, cue + gap + click and tick-separated padding refuse), loudness, provenance-strict with exact licence host and no userinfo URLs, record-eq asset_id/beat/anchor, record-sha-full sfx_sha against the delivered bytes with --forbid status,result,reviewer_verdict,score (no maker failure or self-approval inside provenance), fit and licence_proof min-words, candidates chosen-source-from provenance with any candidate/chosen-looking line that does not parse exactly refused (indented, numbered, heading, backtick, equals-sign, chosen2, fullwidth-colon and the-chosen second-chosen lines refuse; candidate sources distinct ignoring scheme and percent-encoding, userinfo refused), note asset/beat/anchor equal plus source_host and fit bound to provenance with --no-failed on the success branch, duplicate keys refused in provenance and note in every visible form including heading bound-key lines; every deliverable branches on the exact front-matter lifecycle value via frontmatter-lifecycle, never a grep prefix, so FAILEDXYZ or a quoted body lifecycle line cannot seal through the no-candidate shape and a missing or duplicate lifecycle key refuses both branches and any capitalised, indented or heading lifecycle line beside the exact front-matter value refuses; FAILED branches test sfx and provenance absence with test ! -e and test ! -L so broken symlinks refuse); then a non-maker opens licence_url and source_url and confirms the licence permits this use, the author matches that page, and judges fit to the plan row; licence unclear = REJECTED. Reviewer-only, not checker-bound: source_url being the actual download page and author truth (the checker binds provenance to the delivered bytes by sha, never to the download), fit quality beyond the word bound, result truth, and reject-reason quality."
film_or_system: film
skills_to_load: []
standards_groups: ["audio", "structure"]
instance_fill: ["scope.asset", "scope.beat", "target_files=[<sfx_file>, <provenance_file>, <candidates_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={sfx_file=<video assets dir>/audio/sfx/<asset_id>.<ext>, provenance_file=<video assets dir>/audio/sfx/<asset_id>.provenance.yaml, candidates_file=<video assets dir>/audio/sfx/<asset_id>.candidates.md, asset_id, beat_id, anchor_word, sfx_min_seconds=standards.audio.sfx_min_seconds, sfx_max_seconds=standards.audio.sfx_max_seconds, sfx_leading_silence_max_s=standards.audio.sfx_leading_silence_max_s, sfx_trailing_silence_max_s=standards.audio.sfx_trailing_silence_max_s, sfx_internal_silence_max_s=standards.audio.sfx_internal_silence_max_s, sfx_internal_silence_total_max_s=standards.audio.sfx_internal_silence_total_max_s, sfx_onset_below_peak_db=standards.audio.sfx_onset_below_peak_db, found_provenance_keys=standards.structure.found_provenance_keys, audio_min_mean_db=standards.audio.audio_min_mean_db, licence_allow=standards.structure.licence_allow, found_lufs_min=standards.audio.found_audio_lufs[0], found_lufs_max=standards.audio.found_audio_lufs[1], found_audio_tp_max=standards.audio.found_audio_tp_max, lead_inbox}"]
info_flow: "PDF->assets"
compartment: beat
deliverables: [{"kind": "file", "path": "<sfx_file>", "check": "bash -c \"lc=\\$(python3 plans/core/jobs/asset_checks.py frontmatter-lifecycle plans/job_instances/<instance_id>.md) && if [ \\\"\\$lc\\\" = FAILED ]; then test ! -e <sfx_file> && test ! -L <sfx_file> && test ! -e <provenance_file> && test ! -L <provenance_file>; else python3 plans/core/jobs/asset_checks.py streams <sfx_file> --video 0 --audio 1 --other 0 && python3 plans/core/jobs/asset_checks.py audio-ext <sfx_file>; fi\""}, {"kind": "file", "path": "<sfx_file>", "check": "bash -c \"lc=\\$(python3 plans/core/jobs/asset_checks.py frontmatter-lifecycle plans/job_instances/<instance_id>.md) && if [ \\\"\\$lc\\\" = FAILED ]; then test ! -e <sfx_file> && test ! -L <sfx_file> && test ! -e <provenance_file> && test ! -L <provenance_file>; else python3 plans/core/jobs/asset_checks.py duration <sfx_file> --min <sfx_min_seconds> --max <sfx_max_seconds>; fi\""}, {"kind": "file", "path": "<sfx_file>", "check": "bash -c \"lc=\\$(python3 plans/core/jobs/asset_checks.py frontmatter-lifecycle plans/job_instances/<instance_id>.md) && if [ \\\"\\$lc\\\" = FAILED ]; then test ! -e <sfx_file> && test ! -L <sfx_file> && test ! -e <provenance_file> && test ! -L <provenance_file>; else python3 plans/core/jobs/asset_checks.py signal <sfx_file> --min-db <audio_min_mean_db>; fi\""}, {"kind": "file", "path": "<sfx_file>", "check": "bash -c \"lc=\\$(python3 plans/core/jobs/asset_checks.py frontmatter-lifecycle plans/job_instances/<instance_id>.md) && if [ \\\"\\$lc\\\" = FAILED ]; then test ! -e <sfx_file> && test ! -L <sfx_file> && test ! -e <provenance_file> && test ! -L <provenance_file>; else python3 plans/core/jobs/asset_checks.py leading-silence <sfx_file> --max-s <sfx_leading_silence_max_s> --relative-db <sfx_onset_below_peak_db>; fi\""}, {"kind": "file", "path": "<sfx_file>", "check": "bash -c \"lc=\\$(python3 plans/core/jobs/asset_checks.py frontmatter-lifecycle plans/job_instances/<instance_id>.md) && if [ \\\"\\$lc\\\" = FAILED ]; then test ! -e <sfx_file> && test ! -L <sfx_file> && test ! -e <provenance_file> && test ! -L <provenance_file>; else python3 plans/core/jobs/asset_checks.py trailing-silence <sfx_file> --max-s <sfx_trailing_silence_max_s> --relative-db <sfx_onset_below_peak_db>; fi\""}, {"kind": "file", "path": "<sfx_file>", "check": "bash -c \"lc=\\$(python3 plans/core/jobs/asset_checks.py frontmatter-lifecycle plans/job_instances/<instance_id>.md) && if [ \\\"\\$lc\\\" = FAILED ]; then test ! -e <sfx_file> && test ! -L <sfx_file> && test ! -e <provenance_file> && test ! -L <provenance_file>; else python3 plans/core/jobs/asset_checks.py internal-silence <sfx_file> --max-s <sfx_internal_silence_max_s> --total-max-s <sfx_internal_silence_total_max_s> --relative-db <sfx_onset_below_peak_db>; fi\""}, {"kind": "file", "path": "<sfx_file>", "check": "bash -c \"lc=\\$(python3 plans/core/jobs/asset_checks.py frontmatter-lifecycle plans/job_instances/<instance_id>.md) && if [ \\\"\\$lc\\\" = FAILED ]; then test ! -e <sfx_file> && test ! -L <sfx_file> && test ! -e <provenance_file> && test ! -L <provenance_file>; else python3 plans/core/jobs/asset_checks.py loudness <sfx_file> --lufs-min <found_lufs_min> --lufs-max <found_lufs_max> --tp-max <found_audio_tp_max>; fi\""}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"lc=\\$(python3 plans/core/jobs/asset_checks.py frontmatter-lifecycle plans/job_instances/<instance_id>.md) && if [ \\\"\\$lc\\\" = FAILED ]; then test ! -e <sfx_file> && test ! -L <sfx_file> && test ! -e <provenance_file> && test ! -L <provenance_file>; else python3 plans/core/jobs/asset_checks.py provenance-strict <provenance_file> --require <found_provenance_keys>,asset_id,beat,anchor,sfx_sha --licences <licence_allow> && python3 plans/core/jobs/asset_checks.py record-eq <provenance_file> --equal 'asset_id=<asset_id>;beat=<beat_id>;anchor=<anchor_word>' && python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> sfx_sha <sfx_file> --forbid status,result,reviewer_verdict,score; fi\""}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"lc=\\$(python3 plans/core/jobs/asset_checks.py frontmatter-lifecycle plans/job_instances/<instance_id>.md) && if [ \\\"\\$lc\\\" = FAILED ]; then test ! -e <sfx_file> && test ! -L <sfx_file> && test ! -e <provenance_file> && test ! -L <provenance_file>; else python3 plans/core/jobs/asset_checks.py min-words <provenance_file> --words fit:4,licence_proof:4; fi\""}, {"kind": "file", "path": "<candidates_file>", "check": "bash -c \"lc=\\$(python3 plans/core/jobs/asset_checks.py frontmatter-lifecycle plans/job_instances/<instance_id>.md) && if [ \\\"\\$lc\\\" = FAILED ]; then test ! -e <sfx_file> && test ! -L <sfx_file> && test ! -e <provenance_file> && test ! -L <provenance_file> && python3 plans/core/jobs/asset_checks.py candidates <candidates_file> --min 3 --no-chosen; else python3 plans/core/jobs/asset_checks.py candidates <candidates_file> --min 2 --chosen-source-from <provenance_file>; fi\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "bash -c \"lc=\\$(python3 plans/core/jobs/asset_checks.py frontmatter-lifecycle plans/job_instances/<instance_id>.md) && if [ \\\"\\$lc\\\" = FAILED ]; then test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require asset,beat,anchor,result,next --words result:3 --equal 'asset=<asset_id>;beat=<beat_id>;anchor=<anchor_word>' && test ! -e <sfx_file> && test ! -L <sfx_file> && test ! -e <provenance_file> && test ! -L <provenance_file>; else test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require asset,beat,anchor,source_host,fit,result --words fit:4,result:3 --equal 'asset=<asset_id>;beat=<beat_id>;anchor=<anchor_word>' --source-host-from <provenance_file> --fit-from <provenance_file> --no-failed; fi\""}]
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

# AUD-SFX-FIND — Find one licensed sound effect for one planned cue

## 1. Start
One cue, one file. Sound effects are sparse by standard; if the plan row is a second cue on the same beat, STOP and re-plan before finding anything (do_not_pick_when).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the plan row and the beat's words around its anchor
2. audio standards (sfx bounds, onset below peak, loudness) and structure standards (found_provenance_keys, licence_allow)
3. the registry, for reuse

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Search licensed libraries for 3 candidates; record each in the candidates file as `candidate: <id> | source: <url> | reject: <reason, 3+ words>` for the two not picked; candidate/chosen lines sit at column 0 in exactly that shape, no indented, bulleted, numbered, heading, backtick, equals-sign, chosen2, fullwidth-colon, the-chosen or other extra candidate/chosen-looking line; candidate sources distinct ignoring scheme and percent-encoding and carrying no userinfo (the parser refuses any it cannot parse exactly) (4 min).
3. Pick one, trim leading and trailing silence to the standards bounds and leave no internal silence span over sfx_internal_silence_max_s and summed internal silence at most sfx_internal_silence_total_max_s at peak minus sfx_onset_below_peak_db (onset relative to the cue peak, so a quiet blip does not count as the cue and a click cannot bracket padding), write provenance with asset_id, beat and anchor bound to the plan row, fit and licence_proof each at least 4 distinct alphabetic words, and sfx_sha = full sha256 of the delivered file; add the `chosen: <id> | source: <provenance source_url> | fit: <reason>` line; the note's fit copies the provenance fit (3 min).
4. Run every deliverable check (audio-only streams first: a renamed video must refuse); hand to ASSET-REGISTER (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- sfx is audio-only and extension-true: streams video 0, audio 1, other 0 plus audio-ext (video-bearing mp4, wav renamed txt and two-audio-stream files refuse)
- length between sfx_min_seconds and sfx_max_seconds; leading silence inside sfx_leading_silence_max_s, trailing silence inside sfx_trailing_silence_max_s and no internal silence span over sfx_internal_silence_max_s and summed internal silence at most sfx_internal_silence_total_max_s, all measured at peak minus sfx_onset_below_peak_db (a quiet blip before the real cue, a cue padded with trailing silence, and click + gap + cue / cue + gap + click / tick-separated padding refuse)
- provenance-strict: every found_provenance_keys value plus asset_id, beat, anchor, sfx_sha; exact licence host (no subdomain), no userinfo in any *_url, whitespace-only and duplicate keys refused; asset_id/beat/anchor record-eq the plan row; sfx_sha record-sha-full --forbid status,result,reviewer_verdict,score ties provenance to the delivered bytes with no maker failure or self-approval inside it; heading source_url/asset_id lines refuse as duplicates; fit and licence_proof each at least 4 distinct alphabetic words (numeric tokens do not count)
- candidates file proves the three-candidate search: two distinct rejects plus exactly one chosen whose source equals provenance source_url; any candidate/chosen-looking line that does not parse exactly refuses (indented, numbered, heading, backtick, equals-sign, chosen2, fullwidth-colon and the-chosen second-chosen lines refuse; sources distinct ignoring scheme and percent-encoding, userinfo refused)
- note asset/beat/anchor equal this instance, source_host and fit bound to provenance, duplicate note keys refused (no last-wins) and --no-failed on the success branch (result FAILED on a SUBMITTED seal refuses); source download truth, author, result truth and reject-reason quality are reviewer-only, named in review_method
- integrated loudness and true peak inside the found-audio standards
- FAILED no-candidate seals through its own list: every deliverable requires sfx and provenance absent by test ! -e and test ! -L (broken symlinks refuse), 10 is candidates --min 3 --no-chosen, 11 is a note binding asset/beat/anchor/result/next with no provenance bindings; target_files includes the job instance file so claim and seal stamps sit inside the exact-target_files done-check

## 5. Report + git stamp
Subject: `<instance_id> sfx found`
Trailers: `Job-Type: AUD-SFX-FIND@v11` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- No clearly licensed candidate in the time box: `lifecycle: FAILED` with cause no-candidate, never a doubtful file and never SUBMITTED without one; seal only the candidates file (three distinct reject lines, no chosen, candidates --no-chosen) and a lead note carrying asset, beat, anchor, result and next, with no sfx or provenance file or symlink present (test ! -e and test ! -L on both paths in every FAILED branch) — every deliverable branches on the exact front-matter lifecycle value (frontmatter-lifecycle; FAILEDXYZ, a quoted body line or a duplicate lifecycle key never takes the FAILED branch), so the failure seals through its own list; the lead re-plans the row.
