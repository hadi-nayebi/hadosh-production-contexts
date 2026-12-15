---
type_id: AB-BUILD
title: "Build every variant the spec names, isolated from the base"
group: ab
subgroup: build
version: 10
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
output: "JSON build record {maker, base_sha256, variants:[{variant, fork, score, score_record}]}: one DONE AB-FORK per spec variant, each fork opened and scored into a score record with exactly {variant, fork, fork_sha256, score, scorer} (extra winner/banana keys refuse) tied to the fork bytes, scorer named and not the build maker named in the build record (names compared after stripping whitespace, so scorer = maker plus spaces refuses); the base untouched"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "rerun ab_checks.py build (spec/build/score JSON load strict, duplicate keys at any level refused; build record keys exactly maker/base_sha256/variants, extra winner/hadi_ref refused; child objective equals exactly `variant: <name>` as the whole string, whitespace-padded spec variant names refused; each child's front matter loads strict YAML (duplicate keys at any level, block and flow, refuse — never last-wins hiding a CANCELLED lifecycle) and its target_files refuse the base and every other variant's fork by canonical resolved path (relative, ./ and symlink spellings refuse like absolute); score record keys exactly variant/fork/fork_sha256/score/scorer; forks distinct in path and bytes, never byte-identical to base or each other; build record names its maker and each score record names a scorer who is not that maker, compared after stripping whitespace); the other lead re-scores one variant against its fork — metric application and submit-note result truth are reviewer-proved, the checker proves consistency, scorer naming and (note --no-failed) that the result is not FAILED/banana/negated, with no duplicate bound-key line in heading/table/checkbox/bullet/bold/blockquote/equals/hyphenated form and no status/verdict/lifecycle FAILED line"
film_or_system: film
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.spec_instance", "scope.variants=[<variant_name>, ...]", "source=[AB-SPEC @sha]", "target_files=[<build_record>, <score_record> per variant, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={build_record, score_record=<build_dir>/score-<variant>.json, spec_file, spec_sha256, base_file, base_sha256, lead_inbox}"]
info_flow: "A/B"
compartment: video
deliverables: [{"check": "python3 plans/core/jobs/ab_checks.py build --instance <instance_id> --record <build_record> --spec <spec_file> --spec-sha256 <spec_sha256> --base-file <base_file> --base-sha256 <base_sha256>", "kind": "file", "path": "<build_record>"}, {"check": "bash -c \"echo '<base_sha256>  <base_file>' | sha256sum -c -\"", "kind": "base_unchanged", "path": "<base_file>"}, {"check": "python3 plans/core/jobs/ab_checks.py note --note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --record <build_record> --no-failed", "kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
2. Mint one AB-FORK child per variant named in the spec, each scoped to its own fork only (its target_files name its fork, never the base file or another variant's fork) with objective exactly `variant: <name>` as the whole objective string (a spaced name like `variant: big red` is one variant; a prefix, a second variant line or `variant:big red` refuses; whitespace-padded variant names refuse in the spec shape); count the minted children against the spec variant list before waiting — a missing or extra child is fixed now, never at close (2 min, up to 4 variants; more variants raise the estimate at mint).
3. Wait HELD on children; the kill clock excludes the wait (0 own min). A BLOCKED fork keeps the parent HELD; a CANCELLED or INVALIDATED fork refuses close until a replacement fork for that variant is DONE.
4. Score each fork; write one score record per variant {variant, fork, fork_sha256, score, scorer} naming the scorer (never the build maker) and the JSON build record {maker, base_sha256, variants:[...]} naming the maker, listing every spec variant exactly once with its fork path, finite numeric score and score_record (3 min).
5. Run ab_checks.py build (spec sha pin, strict JSON with duplicate keys refused at any level, exact build-record keys, children count and variants against the spec, every child DONE (front matter strict YAML, duplicate keys refuse) with objective exactly `variant: <name>` and target_files scoped to its own fork by canonical resolved path (relative/./symlink spellings of base or another fork refuse), score records exact keys only, every fork opened, every score finite and equal to its score record on the fork bytes, base sha256 unchanged); submit only on exit 0, with the submit note passing ab_checks.py note --no-failed (result FAILED/banana/negated-positive refuses; duplicate bound-key lines in heading/table/checkbox/bullet/bold/blockquote/equals/hyphenated forms and status/verdict/lifecycle FAILED lines refuse) (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- ab_checks.py build exits 0: spec file sha256 equals spec_sha256; spec, build record and score records load strict (duplicate JSON keys at any level refuse, never last-wins); build record keys exactly maker/base_sha256/variants (extra winner/hadi_ref refuse, never flipping the note shape); exactly one DONE AB-FORK child per spec variant (child front matter loads strict YAML — duplicate keys at any level, block and flow-mapping, refuse, never last-wins; child objective equals exactly `variant: <name>` whole, spaced names match whole, whitespace-padded spec names refuse; each child's target_files refuse the base file and every other variant's fork by canonical resolved path, so relative `base.json`, `./base.json`, a relative other-fork name and a symlink-to-base target refuse like absolute spellings; score record keys exactly variant/fork/fork_sha256/score/scorer, extra winner/banana refuse), no CANCELLED/INVALIDATED/BLOCKED child, build record lists every variant once with an existing fork in that child's target_files and a finite score equal to its score record (fork_sha256 = the fork file's sha256); forks distinct per variant in path and bytes, never byte-identical to base or each other, and build record names its maker and each score record names a scorer who is not that maker after stripping whitespace
- the base file sha256 still equals base_sha256 (one-variable isolation: variants live only in their forks)
- submit note passes ab_checks.py note --no-failed: instance and variant_count lines equal the build record, result at least 3 distinct words and positive, never negated (result FAILED nothing built / banana soup / not built not scored not done refuse on a SUBMITTED seal); no duplicate or contradictory bound-key line in heading, table, checkbox, bullet, bold, blockquote, equals-sign or hyphenated form beside the canonical lines, and no status/verdict/lifecycle FAILED line; result truth itself is reviewer-only

## 5. Report + git stamp
Subject: `<instance_id> ab-build done`
Trailers: `Job-Type: AB-BUILD@v10` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A variant cannot be built inside its fork: that fork seals BLOCKED with the exact cause; the parent stays HELD, never picks from a partial set.
- A fork is CANCELLED or INVALIDATED: close is refused; mint a replacement AB-FORK for that variant or escalate — never close over the gap.
