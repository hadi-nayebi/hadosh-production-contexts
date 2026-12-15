---
type_id: SYS-LENS
title: "Investigate one system lens and fix what it finds"
group: system
subgroup: lens
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["system", "lens", "audit"]
ready_when: "OPS-CONDENSE DONE produced the lens ledger at sha in source (one `lens: <name>` line per entry) AND resolve.lens_name is absent from its last six entries AND the previous entry's next-question is pinned in resolve.prev_next_question AND every file the lens names is in source at sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the lens only reports (a lens that fixes nothing stays off the report); the same lens ran inside the last six ledger entries (the entry check re-proves absence); the fix needs a big-plan yes (fixed_kind proposal only, never recorded as a minted fix); a named file missing from source at sha"
inputs: ["lens ledger @sha (produced by OPS-CONDENSE; last six `lens:` lines and previous next-question read at mint)", "every file the lens names, each @sha in source (resolve.named_files lists them as path@sha)", "structure standards (S1: the decision is recorded, not prose)"]
output: "one ledger entry file: lens, ledger_position, previous_next_question + previous_answer with numbers, investigated, evidence (each named file path@sha), recompute command, found at least 3 words with a number, recompute a runnable python3/bash command naming an existing script, fixed_kind (minted|proposal) + fixed (a minted instance id that exists, or a proposal file under plans/hq/plan/<instance_id>-*), next-question; a big-plan fix is a proposal, never an implemented fix"
estimated_minutes: 12
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "the entry check exits 0 (lens equals resolve.lens_name, absent from the ledger's last six, previous next-question answered in its named field, evidence cites every named file at sha, fixed names an existing minted instance or a proposal file); a non-maker re-runs the recompute command and one number in found"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.video (the lens name is resolve.lens_name, never a scope field: scope holds video/unit/segment/scene/beat only)", "source=[<ledger_file> @sha (OPS-CONDENSE), each named file @sha]", "target_files=[plans/hq/plan/<instance_id>-lens.md, plans/hq/<lead_inbox>/<instance_id>-submit.md] (a file fix is minted as its own instance via OPS-INSTANCE-CREATE, never an extra file in this commit)", "target_paths=[] and may_create_paths=[] (markdown only)", "resolve={lens_name, ledger_file, ledger_position=ledger entries+1 at mint, prev_next_question=previous entry's next-question verbatim, named_files=space list of path@sha for every file the lens names, lead_inbox}"]
info_flow: "review"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-lens.md", "check": "bash -c \"python3 plans/core/jobs/container_checks.py note plans/hq/plan/<instance_id>-lens.md --instance <instance_id> --keys lens,ledger_position,previous_next_question,previous_answer,investigated,evidence,recompute,found,fixed_kind,fixed,next-question --expect lens=<lens_name>,ledger_position=<ledger_position> && grep -Fxq 'previous_next_question: <prev_next_question>' plans/hq/plan/<instance_id>-lens.md && grep -Eq '^previous_answer: .*[0-9]' plans/hq/plan/<instance_id>-lens.md && grep -Eq '^found: ([^ ]+ ){2,}[^ ]*[0-9]' plans/hq/plan/<instance_id>-lens.md && grep -Eq '^recompute: (python3|bash) [^ ]+\\.(py|sh)( |$)' plans/hq/plan/<instance_id>-lens.md && test -f \\\"\\$(sed -n 's/^recompute: \\(python3\\|bash\\) \\([^ ]*\\).*/\\2/p' plans/hq/plan/<instance_id>-lens.md)\\\" && ! grep '^lens:' <ledger_file> | tail -n 6 | grep -Fxq 'lens: <lens_name>' && ev=\\$(sed -n 's/^evidence: //p' plans/hq/plan/<instance_id>-lens.md); for f in <named_files>; do case \\\" \\$ev \\\" in *\\\" \\$f \\\"*) ;; *) exit 1;; esac; done && kind=\\$(sed -n 's/^fixed_kind: //p' plans/hq/plan/<instance_id>-lens.md); fixed=\\$(sed -n 's/^fixed: //p' plans/hq/plan/<instance_id>-lens.md); if test \\\"\\$kind\\\" = minted; then test -f \\\"plans/job_instances/\\$fixed.md\\\"; elif test \\\"\\$kind\\\" = proposal; then case \\\"\\$fixed\\\" in plans/hq/plan/<instance_id>-*) test -f \\\"\\$fixed\\\";; *) exit 1;; esac; else exit 1; fi\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require lens,result --words result:3 --equal lens=<lens_name>"}]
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

# SYS-LENS — Investigate one system lens and fix what it finds

## 1. Start
Investigate for real, fix what it finds. Numbers in the entry are recomputed, never quoted.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. <ledger_file> at its source sha: last six `lens:` lines, previous entry's next-question (= resolve.prev_next_question)
2. each named file in resolve.named_files at its source sha

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Answer the previous next-question with numbers in the entry's previous_answer field (2 min); previous_next_question copied verbatim from resolve.
3. Investigate the lens in the named files; recompute every number and record the recompute command plus evidence as path@sha for each named file (5 min).
4. Fix what it finds by minting the fix instance through OPS-INSTANCE-CREATE (fixed_kind: minted, fixed: its instance id), or write the proposal file when a big-plan yes is needed (fixed_kind: proposal, fixed: its path); write the entry with found numbers and next-question (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (asset files, job file, inbox note); asset job: no JSON file is written, so no `target_paths` apply.
- entry check exit 0: lens equals resolve.lens_name and is absent from the ledger's last six entries, ledger_position equals the minted position, previous_next_question verbatim with a numbered previous_answer, evidence line carries each named file path@sha as an exact token, recompute is a python3/bash command naming an existing script, found is at least 3 words with a number
- fixed_kind minted names an instance file that exists in plans/job_instances/, or proposal names an existing file under plans/hq/plan/<instance_id>-*; any other existing file refuses; a big-plan change is never recorded as minted
- inbox note passes asset_checks note naming the instance and lens (whitespace-only refused)

## 5. Report + git stamp
Subject: `<instance_id> lens done`
Trailers: `Job-Type: SYS-LENS@v3` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- The lens finds a big-plan question: write the proposal, never implement without Hadi yes.
