---
type_id: AUD-EAR-VERDICT
title: "Final-run ear check of one beat's audio: keep or swap, never a hold"
group: asset
subgroup: audio
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["asset", "audio", "ear", "final-run"]
ready_when: "the final run has started for this unit (UNIT-FINAL100 claimed or DONE) AND the beat's take is the one the final capture will use"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "before the final run (the ear is never a gate earlier); the listener made this take"
inputs: ["the beat's audio take @sha with its duration", "the beat's locked words @sha", "the take maker_run", "audio + transcript standards{}"]
output: "one verdict file: verdict keep|swap, the timestamp and words of any problem, and for swap the exact one-swap fix type (AUD-VOICE-TAKE or AUD-EDIT); nothing downstream ever waits on it"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the deterministic verdict check passes; a swap is accepted only with a timestamp inside the take, problem words and a named fix type"
film_or_system: film
skills_to_load: []
standards_groups: ["audio", "transcript"]
instance_fill: ["scope.beat", "source=[take @sha, locked words @sha, take maker_run, take duration]", "target_files=[<verdict_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={verdict_file=<unit_dir>/ear/<beat_id>_<take_sha>.md, take_sha, take_duration_s, lead_inbox}"]
info_flow: "review"
compartment: beat
deliverables: [{"kind": "file", "path": "<verdict_file>", "check": "bash -c \"f=<verdict_file>; test \\\"\\$(grep -c '^verdict:' \\$f)\\\" = 1 && grep -q '^take_sha: <take_sha>\\$' \\$f && { { grep -q '^verdict: keep\\$' \\$f && ! grep -q '^fix_type:' \\$f; } || { grep -q '^verdict: swap\\$' \\$f && grep -Eq '^fix_type: (AUD-VOICE-TAKE|AUD-EDIT)\\$' \\$f && grep -Eq '^problem: .+' \\$f && t=\\$(sed -n 's/^timestamp_s: //p' \\$f) && awk -v t=\\$t -v d=<take_duration_s> 'BEGIN{exit !(t>=0 && t<=d)}'; }; }\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "bash -c \"grep -qw '<instance_id>' plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -qwE 'keep|swap' plans/hq/<lead_inbox>/<instance_id>-submit.md\""}]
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

# AUD-EAR-VERDICT — Final-run ear check of one beat's audio: keep or swap, never a hold

## 1. Start
Hadi's ear is never a gate: this runs only at the final run, and any problem is one atomic swap. Listen once at normal speed with the words in front of you.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the take and its words
2. audio standards (pace, loudness, pronunciation notes)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Confirm the claimer is not the take maker; listen once with the words; note any timestamp where it is wrong (5 min).
3. Write the verdict: exactly one verdict line; swap adds timestamp_s, problem words and fix type (3 min).
4. Non-maker gate: listener claimed_by differs from take maker_run in source; equal refuses at claim (record both in the note).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- exactly one verdict line, keep or swap, naming the take sha
- swap carries timestamp_s inside the take, problem words and one fix type; keep carries no fix_type
- listener is not the take maker; nothing downstream ever waits on this verdict

## 5. Report + git stamp
Subject: `<instance_id> ear verdict`
Trailers: `Job-Type: AUD-EAR-VERDICT@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Take missing or not the final one: HELD on that take; never judge a draft take.
