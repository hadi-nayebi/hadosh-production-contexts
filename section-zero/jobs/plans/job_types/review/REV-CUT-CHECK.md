---
type_id: REV-CUT-CHECK
title: "Check one stretch against the reference cut, side by side"
group: review
subgroup: cut
version: 6
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["review", "cut", "parity"]
ready_when: "a UNIT-JSON instance is DONE at the pinned live sha for a span of at most 4 beats AND the reference-cut producer instance and the approved unit-PDF producer instance are pinned by id beside their shas in source, each producer instance front matter strictly parsed (duplicate keys in block/flow/quoted forms refuse) with exactly one lifecycle DONE only (SUBMITTED/IN_REVIEW refuse), exactly one structured scope with one unit, producer type checked (pdf producer is UNIT-PDF; reference producer is a producing catalog type, never review/ops/system), and span coverage read from the reference producer structured resolve.beat_ids field, never a body/prose mention, AND live_duration_s and ref_duration_s are pinned at mint and are mint-asserted reviewer-only values: no producer or unit input binds them mechanically, so the reviewer verifies both durations and beat membership against the live stretch and reference cut at claim and a mint pin that does not match the real durations is a mint defect to escalate, never a bar to trust AND the reviewer run is not among the stretch maker runs pinned at mint"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the stretch is not in the live player yet; the reference cut has no matching span; the span is over 4 beats (split at mint, never sampled); the question is one frame (REV-FRAME-PROOF) or the whole phone watch (REV-PHONE-WATCH)"
inputs: ["live stretch at pinned sha (UNIT-JSON DONE instance)", "reference cut path, sha and producer instance id", "pinned span beat ids (at most 4) in order", "live_duration_s and ref_duration_s pinned at mint", "stretch maker runs", "unit PDF with producer instance id", "visual + structure standards{}"]
output: "one verdict file covering every pinned beat exactly once: at-parity or below-cut per beat with live/reference timestamps, one gap per below-cut beat naming a catalog fixing type, score_cap pinned at mint on a below-cut verdict"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "review_checks.py cut-check passes (pinned beat order, strictly increasing timestamps inside pinned durations, verdict consistency, gap-per-below-beat with producing-type fixes only, duplicate wrong_cut refused, non-maker) and cut-note binds the note to the verdict (honest verdict below-cut/at-parity exempt from note --no-failed positive list while result gate refuses FAILED, distant/hardly/curly-apostrophe negation, rejected/killed/cancelled and embedded bound keys); producer instances strictly DONE with structured scope/beat_ids and checked producer type; live/ref duration pins are mint-asserted reviewer-only; a second non-maker re-checks one below-cut beat or the pass"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.unit", "source=[UNIT-JSON DONE instance @live_sha, reference cut @reference_sha with reference_producer instance id, unit PDF @sha with pdf_producer instance id, maker runs]", "target_files=[<unit_dir>/cut_check_<live_sha>.md, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={unit=<scope.unit>, unit_dir, live_sha, reference_cut, reference_sha, reference_producer=producer instance id of the reference cut, pdf_producer=producer instance id of the approved unit PDF, beat_ids=csv of at most 4 pinned beat ids in span order, live_duration_s and ref_duration_s=mint-asserted reviewer-only duration pins (no producer/unit input binds them mechanically; reviewer verifies against the real durations at claim), reference_producer front matter carries structured resolve.beat_ids covering the span, maker_runs=csv pinned at mint, score_cap=79 type-fixed below-cut cap (cut-check refuses any other value; no standard id carries it), reviewer_run=filled at claim, lead_inbox}"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/cut_check_<live_sha>.md", "check": "python3 plans/core/jobs/review_checks.py cut-check <unit_dir>/cut_check_<live_sha>.md --sha <live_sha> --reference-sha <reference_sha> --beats <beat_ids> --catalog plans/job_types --score-cap <score_cap> --reviewer-run <reviewer_run> --maker-runs <maker_runs> --live-duration-s <live_duration_s> --ref-duration-s <ref_duration_s> --reference-producer <reference_producer> --pdf-producer <pdf_producer> --instances-dir plans/job_instances --unit <unit>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require verdict,sha,gaps,result --words result:3 --no-failed && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'sha=<live_sha>' && python3 plans/core/jobs/review_checks.py cut-note plans/hq/<lead_inbox>/<instance_id>-submit.md <unit_dir>/cut_check_<live_sha>.md"}]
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

# REV-CUT-CHECK — Check one stretch against the reference cut, side by side

## 1. Start
The cut is the floor for camera, look and 3D, never a ceiling and never copied where it is objectively wrong (visual V2: real 3D only; structure S1: every decision in JSON or assets). Below-cut work never goes live. Confirm at claim that your run id is not in the pinned maker_runs (normalized compare: case and zero-width/format characters fold); if it is, do not claim. live_duration_s and ref_duration_s are mint-asserted reviewer-only: verify them against the real live and reference durations yourself, no checker binds them to a producer or unit input.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the live stretch and the reference span at their pinned shas, with the pinned beat_ids
2. the unit PDF
3. visual V2 and structure S1; the score_cap and maker_runs pins

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Line up live and reference on the same transcript span; confirm reference_producer and pdf_producer instances in source are strictly DONE (exactly one lifecycle, structured scope unit, checked producer type, reference structured resolve.beat_ids covering the span, never prose mentions) and verify the mint-asserted live_duration_s/ref_duration_s against the real durations (reviewer-only, unbound by any checker); record sha, reference_sha and reviewer_run in the verdict file (2 min).
3. Walk every pinned beat in pinned order (at most 4, about 1 min each): camera, look, real 3D (V2), motion; one `beat <id>: at-parity|below-cut live_at_s: <t> ref_at_s: <t>` line per beat in that order, timestamps strictly increasing and inside 0..live_duration_s / 0..ref_duration_s, no beat skipped or repeated (4 min).
4. Write exactly one verdict line; below-cut adds `score_cap: <score_cap>` and one `gap: beat <id> <gap in 3+ words> fix: <producing catalog type, never review/ops/system>` per below-cut beat and none for at-parity beats; an objectively wrong cut choice gets at most one `wrong_cut: beat <id> cite: <3+ words>` per beat and that beat is never marked below-cut for it (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Claim commit touches the job file only; submit commit touches exactly `target_files` (job file and inbox note included); no JSON file is written, so no `target_paths` apply.
- review_checks.py cut-check exit 0: strict verdict format (unknown/indented/contradictory lines refuse), 1..4 pinned beats, full-length sha/reference_sha, score_cap exactly the type-fixed 79, present positive duration pins with timestamps strictly inside them, beat lines in pinned order, verdict agrees with the beat lines, one atomic producing-type gap per below-cut beat (composite/reviewer-lane fixes refuse), wrong_cut never on every beat, reference/pdf producer front matter strictly parsed (duplicate lifecycle/scope/unit keys in block/flow/quoted forms refuse), exactly one lifecycle DONE only, structured scope unit, producer type checked (UNIT-PDF for pdf, producing type for reference), span coverage from structured resolve.beat_ids never prose, reviewer not a maker (folded fullwidth/dash/underscore/homoglyph/combining compare), producer folded-key/merge/body bound keys refuse, coverage exactly resolve.beat_ids, reference producer atomic builder-lane, gap/wrong_cut embedded bound keys refuse; live_duration_s/ref_duration_s and beat membership beyond that structured coverage are mint-asserted reviewer-only, verified by the reviewer against the real stretch, never mechanically bound
- below-cut carries exactly the pinned score_cap; at-parity carries none
- submit note verdict, gaps and score_cap equal the verdict file (cut-note, strict known keys only, extra contradictory fields refuse), sha pinned, 3+ word positive result (honest verdict below-cut/at-parity seals under note --no-failed; FAILED, distant/hardly/curly negation, rejected/killed/cancelled or embedded verdict/gaps/score_cap keys in result refuse under cut-note and note --no-failed); presence-only note values never seal

## 5. Report + git stamp
Subject: `<instance_id> cut checked`
Trailers: `Job-Type: REV-CUT-CHECK@v6` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Live stretch missing a pinned beat the cut has: that beat is below-cut, gap names the producing type; never average the stretch into a pass or shrink the pinned span.
