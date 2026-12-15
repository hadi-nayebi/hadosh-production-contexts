---
type_id: REV-GATE-BUILD
title: "Build one executable gate for a mistake class seen twice"
group: review
subgroup: gate
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["review", "gate", "checker"]
ready_when: "a mistake class has recurred at least twice with evidence (lesson or mistakes ledger) AND no existing checker refuses it"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "first occurrence (a lesson row is enough); an existing checker already refuses it (fix the wiring instead); the gate would need a taste judgement (that stays reviewer work)"
inputs: ["mistake evidence (lesson/ledger ids)", "the tool the gate belongs in"]
output: "one checker rule with a planted bad case refused and a good case passing, wired into the tool selftest"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the selftest passes with the planted cases; a non-maker runs one fresh bad input of the same class and confirms refusal"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.tool", "source=[lesson ids, tool @sha]", "target_files=[<tool_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={tool_file, lead_inbox}"]
info_flow: "review"
compartment: none
deliverables: [{"kind": "file", "path": "<tool_file>", "check": "python3 <tool_file> --selftest"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
A rule written twice is a gate not built. The gate refuses the mistake, it does not warn about it.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the mistake evidence
2. the tool and its selftest
3. structure standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Reproduce the mistake on the current tool; capture the passing bad input (2 min).
3. Add the refusal rule in the tool that owns the check (4 min).
4. Plant the bad case and a good case in the selftest; run it (3 min).
5. Name the gate in the lesson row; hand to the lead (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- planted bad case refused, good case passes, selftest green
- gate lives in the owning tool, not a new script per mistake
- lesson row names the gate

## 5. Report + git stamp
Subject: `<instance_id> gate built`
Trailers: `Job-Type: REV-GATE-BUILD@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- The class cannot be decided mechanically: say so in the note with the evidence and keep it reviewer work; never build a gate that guesses.
