---
type_id: AUD-WORD-ONSETS
title: "Word onset table for one beat take, forced-aligned to the locked text"
group: asset
subgroup: audio
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "audio", "onsets", "beat"]
ready_when: "AUD-VOICE-TAKE instance for this beat DONE at source sha AND BEAT-TEXT-FILL instance DONE at source sha (locked words the table must match, C27) AND parent UNIT-AUDIO-PASS instance minted this row AND a pinned forced aligner is installed (OPS-INFRA-REPAIR aligner job DONE) AND audio standards carry onset_min_confidence"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "aligner not installed/pinned (HELD on the OPS-INFRA-REPAIR aligner job — no instance mints before it); onset_min_confidence standard missing (STOP at mint, D2); take sha mismatched; beat silent by the approved plan"
inputs: ["take_file + take_record @sha from AUD-VOICE-TAKE", "unit file @sha with beat.text (locked words)", "audio standards (A2 one word table per take keyed by take sha, A4 machine gate)", "transcript + structure groups (T1, S2, S3)"]
output: "words_file JSON {take_sha256, items[{id, w, t0, t1, conf}]} — the compartments/3 table destined for beat.audio.words via the manifest (BEAT-AUDIO-LINK copies it inline; words_ref is refused, C18); word ids beat-local w1..wn in locked-text order; below-floor word = HELD naming the word id, never an invented onset"
estimated_minutes: 4
size_bucket: 5
kill_at_minutes: 10
reviewer: "non-maker"
review_method: "every deliverable command exits 0; non-maker re-runs the aligner command recorded in the note and confirms onsets reproduce within the standards aligner tolerance, and re-runs the planted refusals (past-end, empty, wrong word, stale sha, conf out of range)"
film_or_system: film
skills_to_load: []
standards_groups: ["audio", "transcript", "structure"]
instance_fill: ["scope.unit", "scope.beat", "source=[<take_file> @sha, <unit_file> @sha]", "target_files=[<words_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "depends_on_instances=[<AUD-VOICE-TAKE instance>, <BEAT-TEXT-FILL instance>]", "resolve={unit_file, beat_id=scope.beat, take_file, take_name=basename of take_file, take_root=dir holding take_file, take_sha256=from take_record at mint, take_duration_s=from take_record at mint, words_file=<video assets dir>/audio/takes/<beat_id>.words.json, confidence_floor=standards.audio.onset_min_confidence, aligner=<pinned aligner name/version from OPS-INFRA-REPAIR aligner job>, scratch_dir=<per-instance scratch path>, lead_inbox}"]
info_flow: "transcript->assets"
compartment: beat
deliverables: [{"kind": "file", "path": "<words_file>", "check": "bash -c \"jq --slurpfile w <words_file> --arg bid <beat_id> --arg take <take_name> --arg sha <take_sha256> --argjson dur <take_duration_s> '{schema:\\\"compartments/3\\\",unit:{id:\\\"wrapper\\\",visual:{background:{asset:\\\"wrapper-bg\\\"}},scenes:[],beats:[{id:$bid,audio:{take:$take,take_sha256:$sha,take_dur_s:$dur,lead_s:0,tail_s:0,transcript:([.unit.beats[]|select(.id==$bid)][0].text),words:$w[0]}}]}}' <unit_file> > <scratch_dir>/<instance_id>-wrapper.json && python3 plans/core/compartments/compartments_core.py check <scratch_dir>/<instance_id>-wrapper.json --take-root <take_root>\""}, {"kind": "file", "path": "<words_file>", "check": "jq -e --argjson floor <confidence_floor> '(.items|length>0) and ([.items|to_entries[]|.value.id==(\"w\"+((.key+1)|tostring))]|all) and all(.items[]; (.conf>=$floor and .conf<=1 and (.id|type==\"string\") and (.w|type==\"string\")))' <words_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require aligner,result,next --words result:3,next:3 && grep -Fx 'aligner: <aligner>' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# AUD-WORD-ONSETS — Word onset table for one beat take, forced-aligned to the locked text

## 1. Start
Forced alignment of one take to its locked words. Instances do not mint before the OPS-INFRA-REPAIR aligner job (install + pin forced aligner name/version/command) and the standards-keys job D2 (onset_min_confidence + aligner tolerance) land; the estimate is credible only after the aligner job. The wrapper's unit.visual.background is load-bearing — without it core emits C17 and even a good table refuses. --take-root makes C19 recompute the real take sha/duration, so pinning is not self-asserted.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. take_record (take sha/duration)
2. beat.text locked words
3. audio/transcript/structure standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check (CLAIMABLE, unclaimed, sources present at sha, not FROZEN) → python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>; loser (claimed_by != self at fresh head) takes other work. Then recompute sha256sum <take_file> == <take_sha256> before aligning.
2. Align (2 min): run the pinned forced aligner (name/version/command recorded in the note) against exactly the locked beat text — forced alignment, never free transcription; map items to beat-local ids w1..wn in text order with t0/t1 take-local seconds and conf in [0,1]; any word below <confidence_floor> = HELD held_on that word id, never seal an invented onset. Stressed-onset flag is NOT in this schema (D5, schema decision).
3. Check + seal (1 min): run every deliverable check and the planted refusals; seal; readback re-runs the wrapper core check at the sealed sha; note records aligner name/version/command + invalidation fan-out (take sha change invalidates this instance and BEAT-AUDIO-LINK).

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- compartments_core C02-C05/C18/C19/C26/C27 pass on the wrapper (past-end, empty, wrong word, stale sha, overlapping onsets all refuse)
- confidence floor jq passes (core does not read conf; conf out of range refuses here)
- consumers: ASSET-REGISTER / BEAT-AUDIO-LINK manifest words{take_sha256, items}

## 5. Report + git stamp
Subject: `<instance_id> word onsets for <beat_id>`
Trailers: `Job-Type: AUD-WORD-ONSETS@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 10 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Aligner missing/unpinned or confidence standard missing: HELD held_on the named plan job, never free-transcribe or invent onsets.
