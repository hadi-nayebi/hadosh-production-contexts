---
type_id: PDF-FINAL100
title: "Take a Hadi-stamped unit PDF to a real 99 and record his final 100"
group: pdf
subgroup: hadi-gate
version: 2
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["pdf", "hadi", "final", "unit"]
ready_when: "unit stamped 80 by Hadi, every PDF-APPLY instance from his notes DONE, fresh PASS on the newest sha at 99"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "open apply instances; no fresh PASS on the newest sha"
inputs: ["unit PDF @sha", "STAMPS.md", "PDF-APPLY reports", "fresh_check_<sha>.md"]
output: "Hadi's final 100 recorded on the exact sha; the PDF copied into the shared pack with a changelog line in the same commit"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "review commit carries Hadi-Ref; shared pack file sha equals the stamped sha"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "visual", "structure"]
instance_fill: ["scope.unit", "source=[unit PDF @sha, STAMPS.md @sha]", "target_files=[<unit_dir>/STAMPS.md, plans/shared/<unit pdf>, plans/shared/CHANGELOG.md]"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/STAMPS.md", "check": "grep -q '<sha>.*100.*Hadi-Ref' <unit_dir>/STAMPS.md"}, {"kind": "file", "path": "plans/shared/<unit pdf>", "check": "test \"$(sha256sum plans/shared/<unit pdf> | cut -c1-64)\" = \"<sha>\""}, {"kind": "file", "path": "plans/shared/CHANGELOG.md", "check": "grep -q '<unit>.*<sha>' plans/shared/CHANGELOG.md"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-review.md", "check": "test -f plans/hq/<lead inbox>/<instance_id>-review.md"}]
deliverables: [{"kind": "file", "path": "<unit_dir>/STAMPS.md", "check": "grep -q '<sha>.*100.*Hadi-Ref' STAMPS.md"}, {"kind": "file", "path": "plans/shared/<unit pdf>", "check": "sha256 equals stamped sha"}, {"kind": "file", "path": "plans/shared/CHANGELOG.md", "check": "grep -q '<unit>.*<sha>'"}, {"kind": "hq_note", "path": "plans/hq/<lead inbox>/<instance_id>-review.md", "check": "test -f"}]
hadi_verdict: true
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

# PDF-FINAL100 — Take a Hadi-stamped unit PDF to a real 99 and record his final 100

## 1. Start
After Hadi's 80 and his notes are applied, show him the real 99 for his last 1%. On his 100 the PDF becomes a fixed source: it enters the shared pack and opens the unit's JSON and asset lines.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. STAMPS.md and every Hadi feedback file for the unit
2. the fresh check on the newest sha
3. plans/shared/README (only 100% PDFs, changelog in the same commit)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Send the 99 with a voice note listing what changed from his notes (2 min).
3. On his 100: record it in STAMPS.md with his message id (1 min).
4. Copy the exact PDF into plans/shared with a changelog line, same commit (2 min).
5. Fire readiness: OPS-INSTANCE-CREATE mints the unit's UNIT-FILL-PDF and ASSET-PLAN (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- STAMPS.md row: sha, 100, Hadi message id
- shared pack file is byte-identical to the stamped sha
- changelog line in the same commit
- UNIT-FILL-PDF and ASSET-PLAN instances exist for the unit

## 5. Report + git stamp
Subject: `<instance_id> Hadi final unit PDF`
Trailers: `Job-Type: PDF-FINAL100@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
