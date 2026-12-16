---
type_id: AB-PICK
title: "Pick the A/B winner by the spec decision rule and Hadi verdict"
group: ab
subgroup: pick
version: 11
status: draft-for-review
kind: atomic
children: []
owner: lane
role: lead
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ab", "pick", "verdict"]
ready_when: "AB-BUILD DONE at the source sha with every variant scored AND the lead's verdict record of Hadi's verdict written and sha-pinned"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "any variant unscored or BLOCKED; the decision rule in the spec does not cover the scores; Hadi verdict not yet given (HELD on Hadi)"
inputs: ["AB-BUILD JSON build record @sha with its sha256 build_sha256 pinned at mint: every variant scored", "AB-SPEC spec file @sha with its sha256 spec_sha256 pinned at mint: decision rule", "Hadi verdict recorded by the lead as verdict record {hadi_ref, winner, writer, outcome?} @sha with verdict_sha256 pinned at mint, before this pick runs; writer names the lead who recorded it; outcome is required there when Hadi chose sequence"]
output: "JSON pick record {winner, losers, scores, rule, hadi_ref, outcome}: outcome is keep-base | keep:<alt> | sequence:<order> (Hadi 2026-12-11: keep one, or both in sequence); losers are exactly the variants the outcome does not keep; scores copied from the build record, rule verbatim from the spec"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "rerun ab_checks.py pick (pure-rule metric word must equal the spec metric — highest banana refuses; evidence cites each variant-score pair bound together, not variant and score present independently, and every qualifier word addressed whole-word, not only keyword-introduced qualifiers and not substring; minus sign is a score sign, never an evidence separator); qualified-rule judgement is reviewer-only: the reviewer re-applies the qualifier from rule_evidence, no checker proves it; ab_checks.py pick refuses a verdict record naming no writer; the writer is the lead recording Hadi verdict, provenance beyond the pinned sha is reviewer-checked; rerun ab_checks.py note --no-failed (FAILED result and capitalised/indented duplicate bound keys refuse); spec variants bound duplicate-free exactly to build variants, duplicate JSON keys refused, bool scores refused; rerun ab_checks.py pick on pure-rule trailing punctuation (highest score!/highest score, recompute), short qualifier words incl. variant names addressed beyond citations, exact pick/verdict record keys, and non-string losers refusing exit 3; rerun ab_checks.py note --no-failed on heading/table/checkbox/bullet/bold/blockquote/equals-sign/hyphenated duplicate bound keys, status/verdict FAILED lines and a negated positive result; outcome planted tests (missing, banana, keep, keep:C vs winner B, keep:base, keep-base with non-base winner, sequence:B, sequence:B,B, sequence:B,Z, sequence:C,B, kept-also-loser, list-typed outcome, sequence without verdict outcome, verdict/pick outcome mismatch) refuse and sequence:B,C with the matching verdict passes"
film_or_system: film
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.spec_instance", "source=[AB-BUILD @sha, AB-SPEC @sha, verdict record @sha]", "target_files=[<pick_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={pick_record, build_record, build_sha256, spec_file, spec_sha256, verdict_record, verdict_sha256, hadi_ref, lead_inbox}"]
info_flow: "A/B"
compartment: video
ab_role: resolver
ab_existing: record
deliverables: [{"check": "python3 plans/core/jobs/ab_checks.py pick --record <pick_record> --build-record <build_record> --build-sha256 <build_sha256> --spec <spec_file> --spec-sha256 <spec_sha256> --hadi-ref <hadi_ref> --verdict-record <verdict_record> --verdict-sha256 <verdict_sha256>", "kind": "file", "path": "<pick_record>"}, {"check": "python3 plans/core/jobs/ab_checks.py note --note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --record <pick_record> --no-failed", "kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# AB-PICK — Pick the A/B winner by the spec decision rule and Hadi verdict

## 1. Start
The rule decides, Hadi confirms. A pick that cannot cite the rule and both scores is not a pick. Pick record is JSON {winner, losers, scores, rule, hadi_ref, rule_evidence?}; ab_checks.py pick recomputes a pure highest/lowest rule from the sha-pinned build scores, requires rule_evidence citing every variant's metric value (and addressing any qualifier) for any other rule, and verifies hadi_ref and winner against the sha-pinned verdict record — picking by taste, a doctored build record or an invented hadi_ref cannot seal. ab_checks.py pick also binds spec variants to build variants (duplicate-free set exactly equal; spec [X,Y,Z] or [] against build A/B/C refuses), refuses duplicate JSON keys in pick/build/spec/verdict records, and requires pick scores numeric non-bool exactly equal to build scores (true vs 1 refuses). ab_checks.py pick treats highest/lowest plus metric plus trailing punctuation only ("highest score!"/"highest score,") as a pure rule that recomputes the winner, counts short qualifier words including variant names ("but not B"/"unless A") as qualifier words to address beyond the pair citations, refuses pick records whose keys are not exactly winner/losers/scores/rule/hadi_ref plus optional rule_evidence and verdict records whose keys are not exactly hadi_ref/winner/writer, and validates losers are all strings before set operations so malformed records refuse exit 3, never crash. Every pick names its outcome (v11, AB_MODEL F7): keep-base (winner is the variant named base; AB-RETIRE archives the alts), keep:<alt> (alt equals winner; AB-RETIRE writes its overrides into base), or sequence:<v1>,<v2>[,...] (Hadi's choice to keep both in order, led by the winner; only allowed when his verdict record carries the same outcome; minted downstream as a base structure edit with invalidation). Losers are exactly the variants not kept, so a variant kept in sequence is never retired.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the AB-BUILD build record at sha: variants and scores; its sha256 equals build_sha256
2. the AB-SPEC spec file at sha: metric and decision rule; its sha256 equals spec_sha256
3. the verdict record at sha: Hadi's hadi_ref, winner and the writer who recorded it; its sha256 equals verdict_sha256

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Apply the spec decision rule to the build-record scores; name the winner and every loser. A pure highest/lowest rule is recomputed by ab_checks.py; any qualified or judgement rule needs rule_evidence citing every variant-score pair as `<variant> <score>` (swapped scores refuse; a minus sign is part of the score, never a separator, so `A -10` cites -10 only and refuses for a true +10, while an honest -10 passes) and addressing every qualifier word in the rule in whole words including short words and variant names ("highest score but not B"/"unless A" must be addressed beyond the pair citations; trailing punctuation only, "highest score!"/"highest score,", stays a pure recomputed rule), not only keyword-introduced qualifiers (a comma qualifier like "highest score, cost must not double" must be addressed; substring words refuse), for the reviewer to re-apply (2 min).
3. Wait HELD on Hadi verdict; the kill clock excludes the wait (0 own min). The lead records the verdict {hadi_ref, winner, writer} naming themselves as writer and pins its sha before this pick is minted claimable.
4. Write the JSON pick record with exactly the keys winner/losers/scores/rule/hadi_ref/outcome plus optional rule_evidence (outcome keep-base | keep:<winner> | sequence:<winner>,<other>[,...], the last only when the verdict record says the same) (extra keys refuse; the verdict record is exactly hadi_ref/winner/writer): winner, losers (every variant the outcome does not keep, all strings — a nested/non-string loser refuses exit 3), scores copied exactly from the build record as numbers, never booleans (duplicate JSON keys in the pick record refuse; spec variants must be a duplicate-free set exactly equal to the build variants), rule verbatim from the spec, hadi_ref as Hadi's message id, rule_evidence where the rule is not pure highest/lowest; run ab_checks.py pick and submit only on exit 0 (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- ab_checks.py pick exits 0: build record, spec and verdict record sha256 equal their mint-time pins, winner and losers exactly partition the build-record variants, pick scores equal build scores, rule is the spec decision_rule verbatim and recomputes to the winner (pure highest/lowest) or carries rule_evidence citing every variant-score pair bound together (`<variant> <score>`; swapped-score evidence refuses) and addressing every qualifier word in the rule in whole words, not only unless/if-introduced ones ("highest score, cost must not double" with evidence never mentioning cost refuses; substring qualifier words refuse); a minus sign is the score's sign, never a pair separator (`A -10`/`A = -10` refuse for a true +10, honest -10 passes), hadi_ref and winner equal the verdict record's and the verdict record names its writer (no-writer verdict refuses); pure rule metric word equals spec metric and evidence variant-score citations are paired and qualifier words are word-boundary; spec variants are a duplicate-free set exactly equal to the build-record variant set (spec [X,Y,Z] or [] against build A/B/C refuses), duplicate JSON keys in pick/build/spec/verdict records refuse, and pick scores are numeric non-bool exactly equal to build scores (true against build 1 refuses); pure rule allows trailing punctuation only ("highest score!"/"highest score," recompute the winner, a non-highest winner refuses), short qualifier words including variant names count and must be addressed beyond the pair citations ("highest score but not B"/"unless A" with citation-only evidence refuses), pick record keys are exactly winner/losers/scores/rule/hadi_ref plus optional rule_evidence and verdict record keys exactly hadi_ref/winner/writer (extra actual_winner/loser/banana keys refuse), and losers are all strings validated before set operations (nested-list losers refuse exit 3, never crash)
- outcome (v11): ab_checks.py pick refuses a missing, non-string or malformed outcome, keep:<x> unequal to the winner, keep:base spelled for keep-base, keep-base whose winner is not the base variant, a sequence of fewer than two distinct build variants, one not led by the winner, one with a kept variant also listed as loser, and a sequence absent from (or different to) Hadi's verdict record; verdict keys exactly hadi_ref/winner/writer plus optional outcome
- every loser is named exactly once, so AB-RETIRE can be minted per loser from this record
- submit note passes ab_checks.py note --no-failed: instance, winner and hadi_ref lines equal the pick record, result at least 3 distinct words and positive and not negated (result FAILED pick did not happen and result not picked not chosen not done refuse), no capitalised/indented/heading/table/checkbox/bullet/bold/blockquote/equals-sign/hyphenated line repeats a bound key (instance/winner/hadi_ref/result, hadi-ref included) beside the canonical line, and no status/verdict FAILED line

## 5. Report + git stamp
Subject: `<instance_id> ab-pick done`
Trailers: `Job-Type: AB-PICK@v11` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Scores tie or the rule does not cover them: HELD on Hadi with both scores named; never pick by taste. ab_checks.py refuses a tie under a highest/lowest rule.
- Hadi asks for something outside the three outcomes (e.g. a new variant): no pick; that is a new AB-SPEC from his prompt.
