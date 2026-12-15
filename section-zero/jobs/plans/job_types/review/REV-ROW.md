---
type_id: REV-ROW
title: "Review one finished job row against its own contract"
group: review
subgroup: row
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["review", "row"]
ready_when: "the reviewed instance is SUBMITTED or DONE-unreviewed (never DONE) at the pinned submitted sha (full 40-hex, never all-zero) with at most 6 deliverables whose instance records carry the resolved check commands, AND its type file is at a pinned sha, AND the expected-checks file pinned at mint lists that type's deliverable checks with resolve tokens resolved to the reviewed pins (instance, files, shas), one exact command per line in deliverable order, at its pinned sha, AND the reviewer run differs from the reviewed maker run pinned at mint under normalized identity compare (casefold, zero-width/format characters stripped)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the reviewer made or co-made the run; the row is still RUNNING; the reviewed instance has over 6 deliverables (split the review at mint); the review would need a render or a watch (that is REV-FRAME-PROOF or REV-PHONE-WATCH)"
inputs: ["reviewed instance at pinned submitted sha", "its type file at sha", "expected-checks file at sha: reviewed type deliverable checks, tokens resolved at mint", "the deliverable files at the submitted sha", "reviewed maker run"]
output: "one verdict file plans/hq/reviews/<reviewed_instance_id>-verdict.md in strict known-key form (reviewed_instance, submitted_sha, reviewer_run, maker_run, verdict, one check line per reviewed deliverable with its command and re-run exit code, defects named with a catalog fixing type; no other line of any markdown form) and one strict submit note <instance_id>-submit.md"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "review_checks.py row-verdict passes (strict known-key verdict file at the pinned filename; count 1..6; submitted_sha full 40-hex non-zero and bound to the instance seal sha when carried; reviewed instance/type front matter parses with duplicate YAML keys refused, lifecycle SUBMITTED/DONE-unreviewed only, maker_run and deliverable count equal pins, instance deliverables are records whose resolved checks equal the expected-checks lines and template-match the type checks with token values bound to the reviewed pins, no shell metacharacters or leading-dash token values; expected-checks distinct; each check line command exactly equals the expected line; effective only when every exit is 0; not-effective needs a defect per failing check with a producing fix type, review/ops/tldr groups refused; reviewer/maker normalized non-maker) and row-note plus asset_checks note --no-failed --exact-keys bind the strict note (instance/verdict/reviewed_instance/submitted_sha/result exactly once, pinned filenames, positive negation-aware result); a second non-maker spot-checks one re-run exit code or the pass"
film_or_system: system
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["source=[reviewed instance @submitted_sha, its type file @reviewed_type_sha, expected-checks file @sha, maker run]", "target_files=[plans/hq/reviews/<reviewed_instance_id>-verdict.md, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={reviewed_instance_id (never bare instance_id: verdict paths name the reviewed instance, the note names this review instance), submitted_sha, reviewed_type_file, reviewed_type_sha, expected_checks=plans/hq/reviews/<reviewed_instance_id>-expected-checks.txt (mint-resolved exact deliverable commands from the reviewed type at reviewed_type_sha), deliverable_count=reviewed deliverable count pinned at mint, 1..6, maker_run=reviewed run maker, reviewer_run=filled at claim, lead_inbox}"]
info_flow: "review"
compartment: none
deliverables: [{"kind": "file", "path": "plans/hq/reviews/<reviewed_instance_id>-verdict.md", "check": "python3 plans/core/jobs/review_checks.py row-verdict plans/hq/reviews/<reviewed_instance_id>-verdict.md --reviewed-instance <reviewed_instance_id> --submitted-sha <submitted_sha> --deliverable-count <deliverable_count> --reviewer-run <reviewer_run> --maker-run <maker_run> --catalog plans/job_types --expected-checks <expected_checks> --reviewed-instance-file plans/job_instances/<reviewed_instance_id>.md --reviewed-type-file <reviewed_type_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require verdict,reviewed_instance,submitted_sha,result --words result:3 --no-failed --exact-keys && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'reviewed_instance=<reviewed_instance_id>;submitted_sha=<submitted_sha>' && python3 plans/core/jobs/review_checks.py row-note plans/hq/<lead_inbox>/<instance_id>-submit.md plans/hq/reviews/<reviewed_instance_id>-verdict.md"}]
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

# REV-ROW — Review one finished job row against its own contract

## 1. Start
Re-run the contract, never trust the claim (structure S1; TEMPLATE git_schema: the reviewer Run-Id differs from maker_run, not just a different lane). A done row whose checks do not re-run clean is not effective. Confirm at claim that your run id is not the pinned maker_run; the claim commit touches the job file only.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the reviewed instance front matter (deliverables, targets, maker_run) at the submitted sha
2. the type file
3. structure standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Record reviewed_instance, submitted_sha, reviewer_run and maker_run in the verdict file, strict known-key lines only; confirm reviewer is not the maker under normalized compare (1 min).
3. Re-run every deliverable check at the submitted sha exactly as written in <expected_checks> (at most 6, pinned count); one `check <i>: exit <n> cmd: <exact expected-checks line i>` per deliverable, i from 1 to the pinned count, none skipped, repeated or reworded; token values in the expected lines bind to the reviewed instance, its files and shas, never a wrong instance, another file, a semicolon payload or --help (5 min).
4. Write exactly one verdict: effective only if every recorded exit is 0 and no defect lines; not-effective only with a failing exit and one `defect: <3+ words> fix: <catalog type>` per failure, the fix a producing type (review, ops and tldr groups refuse); no heading, table, checkbox, bold, blockquote, equals-sign, quoted, indented or capitalised duplicate or contradictory line, no extra key, no status or FAILED prose anywhere in the verdict file (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Claim commit touches the job file only; submit commit touches exactly `target_files` (job file and inbox note included); no JSON file is written, so no `target_paths` apply.
- review_checks.py row-verdict exit 0: strict known-key verdict file at plans/hq/reviews/<reviewed_instance_id>-verdict.md, exactly one verdict, check lines 1..deliverable_count each command exactly equal to the pinned expected-checks line and to the reviewed instance's resolved deliverable check, token values bound to the reviewed pins, verdict tied to the exits both ways, defect per failing check with a producing fix type (review/ops/tldr refuse), count 1..6, submitted_sha 40-hex non-zero, instance/type provenance joined with duplicate YAML keys refused and lifecycle SUBMITTED or DONE-unreviewed only, reviewer run differs from maker run normalized
- submit note strict known keys at <instance_id>-submit.md: verdict equals the verdict file (row-note), instance/verdict/reviewed_instance/submitted_sha/result each exactly once, reviewed instance and sha pinned, positive negation-aware 3+ word result, asset_checks note --no-failed --exact-keys exit 0; duplicate, markdown-variant or FAILED lines never seal

## 5. Report + git stamp
Subject: `<instance_id> row reviewed`
Trailers: `Job-Type: REV-ROW@v5` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Deliverable missing at the submitted sha: verdict not-effective, defect names the producing type; never review from the working tree.
