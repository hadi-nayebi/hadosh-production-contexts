---
type_id: AB-BUILD
title: "Build every variant the spec names, isolated from the base"
group: ab
subgroup: build
version: 8
status: draft-for-review
kind: composite
children: ["AB-FORK"]
owner: lane
role: lead
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ab", "build", "composite"]
ready_when: "AB-SPEC DONE at the source sha and no AB-BUILD instance open for the same spec"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the spec is not DONE at this sha; another AB-BUILD is open for the same spec; a variant would write outside its fork"
inputs: ["AB-SPEC instance DONE @sha: spec file with variants, metric, decision rule, and its sha256 spec_sha256 pinned at mint", "base file at sha with its sha256"]
output: "JSON build record {maker, base_sha256, variants:[{variant, fork, score, score_record}]}: one DONE AB-FORK per spec variant, each fork opened and scored into a score record {variant, fork, fork_sha256, score, scorer} tied to the fork bytes, scorer named and not the build maker named in the build record (names compared after stripping whitespace, so scorer = maker plus spaces refuses); the base untouched"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "rerun ab_checks.py build (child objective variant parsed as the exact rest of the `variant:` line, spaced names included; forks distinct in path and bytes, never byte-identical to base or each other; build record names its maker and each score record names a scorer who is not that maker, compared after stripping whitespace); the other lead re-scores one variant against its fork — metric application is reviewer-proved, the checker proves consistency and scorer naming only"
film_or_system: film
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.spec_instance", "scope.variants=[<variant_name>, ...]", "source=[AB-SPEC @sha]", "target_files=[<build_record>, <score_record> per variant, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={build_record, score_record=<build_dir>/score-<variant>.json, spec_file, spec_sha256, base_file, base_sha256, lead_inbox}"]
info_flow: "A/B"
compartment: video
deliverables: [{"check": "python3 plans/core/jobs/ab_checks.py build --instance <instance_id> --record <build_record> --spec <spec_file> --spec-sha256 <spec_sha256> --base-file <base_file> --base-sha256 <base_sha256>", "kind": "file", "path": "<build_record>"}, {"check": "bash -c \"echo '<base_sha256>  <base_file>' | sha256sum -c -\"", "kind": "base_unchanged", "path": "<base_file>"}, {"check": "python3 plans/core/jobs/ab_checks.py note --note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --record <build_record>", "kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# AB-BUILD — Build every variant the spec names, isolated from the base

## 1. Start
The parent never writes a variant and never picks: it forks, waits, and closes after the last fork by reading the scores. The pick is AB-PICK. Build record is JSON {maker, base_sha256, variants:[{variant, fork, score, score_record}]}; ab_checks.py build opens every fork, ties it to its AB-FORK child's target_files and ties each score to the score record taken on those exact fork bytes (fork_sha256), with the spec file sha-pinned — a self-reported score or a shrunk spec cannot close the parent.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the AB-SPEC spec file at sha: variant list, metric, decision rule; its sha256 equals spec_sha256
2. the base file and its sha256 from the instance fill
3. standards{} structure group

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Mint one AB-FORK child per variant named in the spec, each scoped to its own fork with objective exactly `variant: <name>` (the whole rest of that line is the variant name, so a spaced name like `variant: big red` is one variant, never truncated to its first word) and the fork path in its target_files; count the minted children against the spec variant list before waiting — a missing or extra child is fixed now, never at close (2 min, up to 4 variants; more variants raise the estimate at mint).
3. Wait HELD on children; the kill clock excludes the wait (0 own min). A BLOCKED fork keeps the parent HELD; a CANCELLED or INVALIDATED fork refuses close until a replacement fork for that variant is DONE.
4. Score each fork; write one score record per variant {variant, fork, fork_sha256, score, scorer} naming the scorer (never the build maker) and the JSON build record {maker, base_sha256, variants:[...]} naming the maker, listing every spec variant exactly once with its fork path, finite numeric score and score_record (3 min).
5. Run ab_checks.py build (spec sha pin, children count and variants against the spec, every child DONE, every fork opened and in its child's target_files, every score finite and equal to its score record on the fork bytes, base sha256 unchanged); submit only on exit 0 (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- ab_checks.py build exits 0: spec file sha256 equals spec_sha256, exactly one DONE AB-FORK child per spec variant (child objective is exactly `variant: <name>` and the checker parses the exact rest of that line, so spaced variant names like "big red"/"small blue" match the spec whole, never as ['big', 'small']), no CANCELLED/INVALIDATED/BLOCKED child, build record lists every variant once with an existing fork in that child's target_files and a finite score equal to its score record (fork_sha256 = the fork file's sha256); forks distinct per variant in path and bytes, never byte-identical to base or each other, and build record names its maker and each score record names a scorer who is not that maker after stripping whitespace (shared/identical fork, unnamed scorer, unnamed maker and scorer = maker plus a trailing space refuse)
- the base file sha256 still equals base_sha256 (one-variable isolation: variants live only in their forks)
- submit note passes ab_checks.py note: instance and variant_count lines equal the build record, result at least 3 distinct words (a one-letter note is refused)

## 5. Report + git stamp
Subject: `<instance_id> ab-build done`
Trailers: `Job-Type: AB-BUILD@v8` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A variant cannot be built inside its fork: that fork seals BLOCKED with the exact cause; the parent stays HELD, never picks from a partial set.
- A fork is CANCELLED or INVALIDATED: close is refused; mint a replacement AB-FORK for that variant or escalate — never close over the gap.
