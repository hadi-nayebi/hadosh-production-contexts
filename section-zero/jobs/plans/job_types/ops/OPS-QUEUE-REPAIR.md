---
type_id: OPS-QUEUE-REPAIR
title: "Diagnose and repair one stuck queue state"
group: ops
subgroup: queue
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "queue", "repair"]
ready_when: "OPS-DISPATCH or the commit queue produced stuck evidence for one named instance: claimed past kill_at, a dependency cycle, an orphan, or a refused commit, with the instance path, its sha, the before-copy sha and the queue-log path pinned at mint"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the state is merely slow inside its bucket (claim-time evidence check refuses); the repair would edit an identity field after claim (kill/reactivate or a -R instead); no evidence kind named"
inputs: ["stuck instance file @sha (path pinned at mint)", "queue log @path pinned at mint", "lifecycle + kill buckets from plans/core/jobs/jobs.py OK_NEXT/BUCKETS (the one named source, imported by ops_checks, never copied)"]
output: "one repair record of exact lowercase key lines only (instance, evidence-kind, evidence-at for past-kill / evidence-ref for refused-commit / cycle members for dependency-cycle, stuck-step, cause, change, exactly one state-after allowed for the evidence kind, held_on only when HELD with held_since freshly stamped, queue-log path equal to the mint-pinned log) plus the repaired instance file itself; never a rerun unchanged, never a no-op, never a stamp-only diff"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "ops_checks queue-repair opens the mint-pinned queue log (refusing a log equal to the record, instance, before-copy or submit paths) and re-derives the evidence (past-kill: evidence-at at or before checker now, tied to a queue-log timestamp naming the instance after claimed_at + 2x kill bucket from jobs.py BUCKETS and stamped kill_at, timestamps compared as aware instants with offsets converted; refused-commit: evidence-ref of at least seven characters and instance id on one log line on word boundaries; dependency-cycle: cycle members form a real depends_on cycle in plans/job_instances with no member in DONE/CONDENSED/KILLED/FAILED/CANCELLED; orphan: parent absent there under a strict total instances join that refuses .MD files, duplicate ids, subdirectories and no-instance_id files), verifies the before-copy sha against the mint-pinned source sha, re-reads the repaired instance (state equals state-after, transition legal, state-after for every evidence kind only CLAIMABLE/HELD/KILLED/ESCALATED/CANCELLED, never SUBMITTED/SEALED/IN_REVIEW/DONE, strict front matter both sides refusing duplicate YAML keys, type-exact diff and identity comparison over the union of before/after keys (a bool never equals an int) including depends_on_instances, attempts, estimated_minutes, done_at, own_minutes, maker_run, claimed_at, held_minutes, held_since, stamp-only diffs refused, stuck-step/cause/change each 3+ distinct words); the submit note carries cause and state-after on their own labelled lines; a non-maker confirms the cause against the queue log r6: the repair diff is an allowlist (only lifecycle and held_on change in front matter, plus held_since stamped and required when state-after is HELD; the instance body is byte-identical to the before-copy); dependency-cycle and orphan state-after share the past-kill/refused-commit allowed set; refused-commit evidence-ref is a commit/ref token distinct from the instance id and generic log words; orphan parent_instance differs from the instance own id; dependency-cycle members are not in terminal/dead DONE/CONDENSED/KILLED/FAILED/CANCELLED states; the record refuses keys outside the allowed set for its evidence kind and any capitalised, indented or prose line repeating or contradicting a bound key; held_on changes only when state-after is HELD, a same-lifecycle repair refuses as a no-op, and HELD held_since is freshly stamped (not future, not a stale unchanged stamp); the note check refuses capitalised/indented bound-key lines, prose asserting a contradictory state-after or cause, and a FAILED result, and any other submit-note prose beyond the labelled cause and state-after lines is reviewer-read. r8: note bound-key gate normalises each line (BOM/zero-width stripped, fullwidth colon folded, markdown link/table/checkbox/code-span/flow-mapping/quoted keys unwrapped, underscore/hyphen variants state_after/instance_id/evidence_kind/held-on treated as the bound keys they name, with or without a colon) and refuses labelled failure assertions in negated/synonymous forms (result DONE? no, completed unsuccessfully, unsuccessful, outcome/status/repair FAILED); queue-repair scans stuck-step/cause/change/held_on values for embedded bound-key/approved/FAILED assertions, binds the queue-log value to the pinned path plus at most a line reference, and matches rerun-unchanged with a hyphen as well as a space; HELD held_since must be fresh within [evidence-1d, evidence+7d] (evidence-at, else latest queue-log timestamp naming the instance, else checker now), not merely changed and not future; dependency-cycle members must carry a lifecycle in the jobs.py lifecycle set before the terminal-state check (lowercase done/banana refuse)."
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.instance", "source=[stuck instance file @sha, queue log @path, evidence kind, kill_at or refused-commit ref]", "target_files=[plans/job_instances/<instance_id>.md, <stuck_instance_file>, plans/hq/plan/<instance_id>-repair.md, plans/hq/<own_inbox>/<instance_id>-submit.md]", "target_paths=[] and may_create_paths=[] (markdown only, no JSON compartment written)", "resolve={stuck_instance_file, stuck_instance_id, stuck_instance_before=<before-copy path pinned at mint>, stuck_instance_before_sha=<full sha256 of the before-copy at mint>, evidence_kind, queue_log=<mint-pinned queue log path>, own_inbox}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/plan/<instance_id>-repair.md", "check": "python3 plans/core/jobs/ops_checks.py queue-repair plans/hq/plan/<instance_id>-repair.md --instance <stuck_instance_file> --before <stuck_instance_before> --instance-id <stuck_instance_id> --instances-dir plans/job_instances --queue-log <queue_log> --before-sha <stuck_instance_before_sha> --submit plans/hq/<own_inbox>/<instance_id>-submit.md"}, {"kind": "hq_note", "path": "plans/hq/<own_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<own_inbox>/<instance_id>-submit.md --instance <instance_id> --contains <stuck_instance_id> --repair-record plans/hq/plan/<instance_id>-repair.md"}]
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

# OPS-QUEUE-REPAIR — Diagnose and repair one stuck queue state

## 1. Start
Diagnose before touching: exact step, exact cause, from the stamps. A bigger limit only when real work was running at the cutoff. Lifecycle states and kill buckets come from jobs.py OK_NEXT/BUCKETS via ops_checks; no second copy of the lifecycle exists in this type.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the stuck instance file and its before-copy at the pinned sha
2. the queue log at the pinned path; the evidence kind (past-kill, dependency-cycle, orphan, refused-commit)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim-time evidence gate: confirm the pinned evidence in the queue log itself (past-kill: claimed_at + 2x kill bucket from jobs.py BUCKETS, and stamped kill_at, both before evidence-at; dependency-cycle: named members form a real depends_on cycle with every member lifecycle in the jobs.py set and no DONE/CONDENSED/KILLED/FAILED/CANCELLED member; orphan: parent_instance absent from plans/job_instances under the strict total join (.MD/duplicate/subdirectory/no-instance_id files refuse); refused-commit: evidence-ref of at least seven characters on a queue-log line naming the instance); merely slow inside its bucket, a missing queue log, or evidence the checker cannot re-derive refuses here (2 min).
3. Reconstruct the timeline from stamps; name the stuck step, cause and evidence kind in the record, each of stuck-step/cause/change in 3+ distinct words (3 min).
4. Apply the smallest change that removes the cause by editing the stuck instance file (it is in target_files): lifecycle only, plus held_on and freshly stamped held_since (not future, not stale unchanged, fresh within [evidence-1d, evidence+7d]) only when state-after is HELD; a same-lifecycle repair is a no-op and refuses (the one named stamp exception), never an identity or other stamp field (claimed_at, held_minutes, attempts, estimated_minutes, done_at, own_minutes, maker_run included; stamp-only diffs refuse) — depends_on_instances is identity, so a dependency fix is kill/reactivate or an OPS-INSTANCE-CREATE fan-out re-pointing unclaimed dependents, never an edit here; partial work is never merged (2 min).
5. Write the repair record as exact lowercase key lines only (no capitalised, indented or prose lines) with exactly one state-after from the full lifecycle (held_on naming the exact input only when HELD) plus evidence-at/evidence-ref/cycle as the kind requires; run ops_checks queue-repair with --instances-dir plans/job_instances, which opens the queue log, re-derives the evidence, and re-reads the instance proving state equals state-after, a real lifecycle change exists (same-lifecycle no-op refuses, held_on-only included), strict front matter refuses duplicate YAML keys, and no identity field changed type-exactly vs the before-copy (bool never equals int) (1 min). The seal note carries `cause: <record cause>` and `state-after: <state>` on their own labelled lines (note --repair-record proves both; capitalised/indented/disguised bound-key lines (normalised: zero-width/fullwidth/link/table/checkbox/code-span/flow/underscore variants), contradictory state-after/cause prose and labelled failure assertions in negated/synonymous forms refuse; record free values embed no bound-key/approved/FAILED assertion and queue-log is the pinned path plus at most a line reference).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (own job file, repaired instance file, repair record, submit note); markdown only, so `target_paths` and `may_create_paths` stay empty and any JSON in the diff refuses.
- record carries instance, evidence-kind, stuck-step, cause, change, queue-log, the kind's evidence line (evidence-at/evidence-ref/cycle) and exactly one state-after, exact lowercase key lines only (capitalised/indented/prose bound-key contradictions refuse); banana/repeated-word text, a nonexistent queue log, fresh claimed_at inside its bucket, and rerun-unchanged all refused by ops_checks
- repaired instance lifecycle equals state-after on re-read; transition legal in jobs.py OK_NEXT (or a documented reactivation to CLAIMABLE); HELD carries matching held_on and freshly stamped held_since (not future, not stale unchanged, fresh within [evidence-1d, evidence+7d]), held_on changes only when HELD; state-after equal to the before lifecycle refused as a no-op even when held_on alone changed
- strict front matter refusing duplicate YAML keys both sides; no identity field changed type-exactly (bool never equals int) vs the sha-verified before-copy over the union of keys, depends_on_instances/attempts/estimated_minutes/done_at/own_minutes/maker_run/claimed_at/held_minutes/held_since included, stamp-only diffs refused; queue-log pinned at mint and never the record/instance/submit file; evidence-at at or before now and tied to a queue-log timestamp, offsets converted; past-kill/refused-commit state-after never SUBMITTED/DONE; partial work never merged
- submit note names the instance and stuck id and carries cause and state-after on their own exact labelled lines, with capitalised/indented bound-key lines, contradictory state-after/cause prose and a FAILED result refused (ops_checks note --repair-record)
- r7: diff allowlist lifecycle (+held_on and freshly stamped held_since only when HELD), same-lifecycle no-op refused, strict duplicate-YAML front matter, type-exact diff, body byte-identical to before-copy, all kinds share the allowed state-after set, evidence-ref a commit/ref token of at least seven characters, no self-parent orphan under the strict total instances join (.MD parent refuses), no DONE/CONDENSED/KILLED/FAILED/CANCELLED cycle members, record exact lowercase key lines within the kind allowlist, note capitalised/indented/contradictory/FAILED lines refused and other note prose reviewer-read
- r8: note bound-key normalisation (BOM/zero-width/fullwidth-colon/link/table/checkbox/code-span/flow-mapping/quoted/underscore-hyphen variants refuse beside the honest labelled lines), labelled failure forms (result DONE? no, completed unsuccessfully, unsuccessful, outcome/status/repair FAILED) refused, record stuck-step/cause/change/held_on values embed no bound-key/approved/FAILED assertion, queue-log value is the pinned path plus at most a line reference, rerun-unchanged hyphen form refused, HELD held_since fresh within [evidence-1d, evidence+7d], cycle-member lifecycle in the jobs.py set

## 5. Report + git stamp
Subject: `<instance_id> queue repaired`
Trailers: `Job-Type: OPS-QUEUE-REPAIR@v7` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Cause is in the type, not the instance: escalate to a type fix with the evidence; never patch instances one by one.
