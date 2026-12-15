---
type_id: REV-GATE-BUILD
title: "Build one executable gate for a mistake class seen twice"
group: review
subgroup: gate
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["review", "gate", "checker"]
ready_when: "at least two lesson or mistakes-ledger ids record the same mistake class AND the owning tool exists at the pinned sha with its selftest count at that sha recorded AND the captured bad input still passes that tool AND the mint search shows no existing checker refuses it"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "first occurrence (a lesson row is enough); an existing checker already refuses it (fix the wiring instead); the gate would need a taste judgement (that stays reviewer work)"
inputs: ["mistake evidence (at least two lesson/ledger ids at sha)", "the tool the gate belongs in, at sha, with its selftest count", "the captured bad input that passes today", "the existing-checker search recorded at mint"]
output: "one checker rule in the owning tool that refuses the mistake class: planted bad and good selftest cases, the captured before-input refused with the gate message, a good input passing, the gate named beside a lesson id"
estimated_minutes: 12
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "review_checks.py gate-build passes (planted PASS labels, selftest count at least the pinned minimum, fresh bad input refused with the gate message, good input passes, lesson line names the gate); a non-maker runs one fresh bad input of the same class and confirms refusal"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["source=[lesson ids at sha, tool @sha with selftest count, existing-checker search note]", "target_files=[<tool_file>, <before_input_file>, <lesson_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={tool_file=path of the owning checker (no scope.tool field exists; the tool lives in resolve), gate_name, bad_case=selftest label of the planted bad case, good_case=selftest label of the planted good case, bad_cmd=command running the tool on <before_input_file>, good_cmd=command running the tool on a good input, gate_message=refusal text the gate prints, before_input_file=plans/hq/gates/<instance_id>-before.<ext>, lesson_file=plans/hq/LESSONS.md, lesson_ids=csv of at least 2 ids, min_selftest_count=selftest count at the source sha plus 2, mistake_class=slug pinned at mint, lead_inbox}"]
info_flow: "review"
compartment: none
deliverables: [{"kind": "file", "path": "<tool_file>", "check": "python3 plans/core/jobs/review_checks.py gate-build --tool <tool_file> --gate-name <gate_name> --bad-case <bad_case> --good-case <good_case> --bad-cmd '<bad_cmd>' --good-cmd '<good_cmd>' --gate-message '<gate_message>' --before-input <before_input_file> --lesson-file <lesson_file> --lesson-ids <lesson_ids> --min-selftest-count <min_selftest_count>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require mistake_class,gate,lesson_ids,fresh_bad_result,result --words result:3 && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'mistake_class=<mistake_class>;gate=<gate_name>;lesson_ids=<lesson_ids>'"}]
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

# REV-GATE-BUILD — Build one executable gate for a mistake class seen twice

## 1. Start
A rule written twice is a gate not built (structure S1: the decision lives in executable code, not prose). The gate refuses the mistake, it does not warn about it. No standard id carries the twice-seen threshold; it is enforced as at least two pinned lesson ids.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the mistake evidence: every pinned lesson id
2. the owning tool and its selftest at the source sha, and the existing-checker search
3. structure standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Reproduce the mistake on the current tool; save the passing bad input as <before_input_file> so any reviewer can rerun the before state (2 min).
3. Add the refusal rule in the tool that owns the check, printing <gate_message>; touch nothing else in the tool — no unrelated checker weakening, which the pinned selftest count and the good-input run expose (4 min).
4. Plant the bad case (<bad_case>) and a good case (<good_case>) in the tool selftest as PASS-labelled cases; run the selftest, <bad_cmd> (must refuse with the gate message) and <good_cmd> (must pass) (3 min).
5. Name the gate beside a lesson id in <lesson_file>; hand to the lead (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Claim commit touches the job file only; submit commit touches exactly `target_files` (job file and inbox note included); no JSON file is written, so no `target_paths` apply.
- review_checks.py gate-build exit 0: both planted labels PASS in the selftest, selftest count at least the pinned minimum (source count + 2, so deleted cases refuse), captured before-input refused with the gate message, good input passes, at least two lesson ids with the gate named beside one
- gate lives in the owning tool, not a new script per mistake; the before-input is a target file, rerunnable by the reviewer
- submit note names instance, mistake class, gate, lesson ids, the fresh bad-input result and a 3+ word result; whitespace-only refused

## 5. Report + git stamp
Subject: `<instance_id> gate built`
Trailers: `Job-Type: REV-GATE-BUILD@v2` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- The class cannot be decided mechanically: say so in the note with the evidence and keep it reviewer work; never build a gate that guesses.
