---
type_id: OPS-MANIFESTO
title: "Hourly manifesto: time-of-day account, chart, voice"
group: ops
subgroup: reporting
version: 6
status: draft-for-review
kind: atomic
children: []
owner: lead
default_lane: lead
side_chats: ["lead"]
filter_tags: ["ops", "reporting", "hourly"]
ready_when: "clock hour boundary reached AND the previous hour's report history and activity stamps are present at their source shas AND ops_checks manifesto-history --absent proves no manifesto for this hour_slice already sealed; missing standard key (structure report_tier_minimal_max_lines / report_tier_standard_max_lines / report_tier_full_max_lines / chart_columns / chart_phone_width_px / chart_min_width_px / chart_min_height_px, audio voice_note_dir) = STOP"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the hour has no activity stamps and no report history (nothing to account for is itself reported by OPS-TLDR, not a manifesto); a manifesto for this hour_slice already sealed (ops_checks manifesto-history --absent exits non-zero)"
inputs: ["report history @sha (report_log lines for the hour; produced by OPS-TLDR and every reporting type through report_log.py)", "activity stamps @sha (start/end per run; produced by OPS-TLDR lead wakes)", "focus file @sha (current critical path; lead-maintained, no producing catalog type — stated plainly)", "structure standards (report_tier_*_max_lines, chart_columns, chart_phone_width_px, chart_min_width_px, chart_min_height_px) and audio voice_note_dir, named keys, missing = STOP", "empty-hour report is OPS-TLDR's, killed-job diagnosis is OPS-QUEUE-REPAIR's; this type only accounts"]
output: "manifesto report file: tier header first, links line second, exact hour/active_minutes/runs/reports/items key lines recomputed from pinned stamps and history, ## Account time-of-day account, idle gaps with causes citing a stamps/history field, two-column chart legible at phone width, voice note + spoken script attached; one history line appended keyed by hour and instance"
estimated_minutes: 25
size_bucket: 30
kill_at_minutes: 60
reviewer: "non-maker"
review_method: "non-maker reruns ops_checks manifesto-report (recomputes the hour's active minutes as the union of run intervals capped at the hour, plus runs/reports/items, from the raw activity stamps and report history — never the manifesto's own numbers) and opens the chart at phone width; a number mismatch or a flat/single-column chart fails"
film_or_system: system
skills_to_load: []
standards_groups: ["structure", "audio"]
instance_fill: ["hour_slice=<YYYY-MM-DDTHH America/New_York; the fall-back repeated wall hour carries its UTC-offset suffix, e.g. 2026-11-01T01-04 first/EDT vs 2026-11-01T01-05 second/EST, and a bare ambiguous slice refuses> (declared instance field, outside the video scope schema; the exact hour token everywhere, manifesto key line and history line alike)", "source=[<report_history> @sha, <activity_stamps> @sha, <focus_file> @sha, <standards_file> @sha]", "target_files=[plans/job_instances/<instance_id>.md, <manifesto_file>, <chart_file>, <voice_file>, <voice_script>, <report_history>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[] and may_create_paths=[] (no JSON written)", "resolve={report_history, activity_stamps, focus_file, standards_file, manifesto_file, chart_file, voice_file, voice_script, lead_inbox, hour_slice, chart_columns, chart_phone_width_px, chart_min_width_px, chart_min_height_px}"]
info_flow: "ops"
compartment: none
deliverables: [{"kind": "report", "path": "<manifesto_file>", "check": "python3 plans/core/jobs/ops_checks.py manifesto-report <manifesto_file> --hour <hour_slice> --stamps <activity_stamps> --history <report_history> --standards <standards_file> --instance <instance_id>"}, {"kind": "record", "path": "<report_history>", "check": "python3 plans/core/jobs/ops_checks.py manifesto-history <report_history> --hour <hour_slice> --instance <instance_id> --manifesto <manifesto_file>"}, {"kind": "chart", "path": "<chart_file>", "check": "bash -c \"python3 plans/core/jobs/asset_checks.py dims <chart_file> --min-w <chart_min_width_px> --min-h <chart_min_height_px> && python3 plans/core/jobs/asset_checks.py content <chart_file> --min-std 8 && python3 plans/core/jobs/ops_checks.py chart-columns <chart_file> --columns <chart_columns> --phone-width <chart_phone_width_px> --standards <standards_file> --min-w <chart_min_width_px> --min-h <chart_min_height_px>\""}, {"kind": "voice", "path": "<voice_file>", "check": "bash -c \"python3 plans/core/jobs/asset_checks.py duration <voice_file> --min 5 --max 600 && python3 plans/core/jobs/asset_checks.py signal <voice_file> --min-db -40 && python3 plans/core/jobs/ops_checks.py spoken-script <voice_script> --voice <voice_file>\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py manifesto-note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --hour <hour_slice> --manifesto <manifesto_file>"}]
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

# OPS-MANIFESTO — Hourly manifesto: time-of-day account, chart, voice

## 1. Start
Hourly manifesto wake. The report is the last step, never the work: account for the hour that already happened, from raw stamps.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. Report history lines inside the hour_slice at source sha (produced by OPS-TLDR/report_log); recompute reports and items (output_count sum) from the lines, never from a previous report's totals. hour_slice is an America/New_York wall hour converted DST-aware to instants; the fall-back repeated hour is two slices distinguished by UTC-offset suffix (2026-11-01T01-04 first/EDT, 2026-11-01T01-05 second/EST), a bare ambiguous slice or a wrong-offset suffix refuses, an offset suffix on any non-fall-back hour refuses (hour identity is canonical by instant, never by spelling), and each fall-back occurrence seals its own manifesto and history line. Offset-aware history/stamp times compare as instants; naive stamps read as New York wall time (first occurrence in the repeated hour, so second-occurrence stamps must be offset-aware). Idle gaps are wall HH:MM-HH:MM within the slice (the first fall-back occurrence's closing gap reads 01:30-01:00).
2. Activity stamps for the same hour (produced by OPS-TLDR wakes); active minutes = union of run intervals clipped to the hour, capped at 60 — parallel runs never double-count; idle gaps of 5+ minutes each need a cause citing a stamps/history field (blocker, held_on, run, tier, output_count, items), one idle line per gap. Stamps and history parse strictly with exact key sets: a stamp is exactly {run,start}, {run,end[,items]} or {run,start,end[,items]}; a report-history line carries only report_log keys (at/job/lane/tier/output_count/rows/blocker/body_sha256/result) and a manifesto line exactly its six keys; garbage lines, duplicate JSON keys or lines, semantic duplicates across shapes (paired start/end plus a single-line stamp for the same run and interval, or same at/job/output_count history lines), capitalised/hyphenated key variants, a history line whose at is not a full timestamp or is in the future, an hour-keyed line carrying output_count or any extra key, an own-instance report line escaping the count, result/status not exactly a sealed value, negative/non-integer output_count and unclosed in-hour runs refuse — repair the source line, never skip it silently.
3. Focus file: the current critical path the manifesto leads with (lead-maintained, no producing type).

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Already-sealed gate first: ops_checks manifesto-history <report_history> --hour <hour_slice> --instance <instance_id> --absent yes must exit 0, else do not pick. Recompute (8 min): from raw stamps and history lines only — active minutes (union of intervals), runs, reports, items, idle gaps with field-cited causes; a number that jumps vs the previous hour is rechecked before it is written.
3. Write (8 min): tier header first, links line second, key lines hour/active_minutes/runs/reports/items with exact values, ## Account time-of-day account, one idle line per gap, faults with fixes; no duplicate or contradictory bound-key line in any markdown form (heading, bullet, checkbox, bold, table, blockquote, equals-sign, hyphenated, capitalised), no status/verdict/lifecycle/result line except exactly a sealed value, no contradictory tier/instance line, no extra record key, exactly one tier header with nothing trailing it; tier within its structure report_tier_*_max_lines cap and bound (MINIMAL only with zero active or a named blocker; FULL only with items).
4. Chart + voice (6 min): chart_columns columns, each with real content, legible scaled to chart_phone_width_px without zoom (all four chart resolve tokens exactly the standards-file values, bound by chart-columns --standards); voice script written first (natural speech, numbers spelled out, no URLs, paths including backslash paths, or ids including every lowercase catalog type id and its underscore/camel spellings — spoken-script check refuses them), voice note recorded from it into voice_note_dir, non-silent (signal check).
5. History (1 min): append exactly one report-history line keyed by hour and instance ({hour, instance, tier, active_minutes, items, at} exactly those keys, no output_count/result/extra keys, tier/active_minutes/items exactly the manifesto values, at a full timestamp at or after the accounted hour ends and not in the future); deliver, never silent; the manifesto-history check refuses a duplicate, a second same-hour line under any instance or offset spelling (offset suffix only on the fall-back hour, identity by instant), a malformed or capitalised-key line, or values not bound to the manifesto.
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (job file, manifesto, chart, voice, voice script, report history, inbox note); no JSON is written, so `target_paths` and `may_create_paths` stay empty.
- manifesto-report exit 0: tier header first, links line second, tier within its line cap and bound, hour/active_minutes/runs/reports/items exactly equal to the recompute from pinned stamps and history (America/New_York hour_slice converted DST-aware, fall-back occurrences distinguished by offset suffix and a bare ambiguous slice refused; active = union of run intervals capped at the hour; stamps/history strict-parsed with semantic duplicates, capitalised keys, no-at and hour-keyed output_count lines refused), ## Account present, idle gaps exactly the recomputed 5+ minute gaps, one line per gap, with field-cited causes, no duplicate/contradictory bound-key line in any markdown form, no status/verdict/lifecycle/result except exactly a sealed value, no extra record key, one tier header with nothing trailing; stamps/history exact key sets with cross-shape semantic duplicates and future/bare-date at refused; a standards file missing any named chart/audio/tier key refuses (missing = STOP)
- manifesto-history exit 0: exactly one history line for this hour_slice by instant (offset suffix only on the fall-back hour, so each occurrence seals once and an offset-spelled ordinary hour refuses) under any instance, carrying exactly {hour, instance, tier, active_minutes, items, at} with tier/active_minutes/items bound exactly to the manifesto and at a full timestamp at or after the hour ends and not in the future (the append is a declared target, never an undeclared edit, never duplicated, never presence-only, no extra keys)
- chart dims + content + chart-columns exit 0: at least chart_min_width_px x chart_min_height_px, non-flat, chart_columns content-bearing columns with a clean gutter, legible at chart_phone_width_px; the chart_columns/chart_phone_width_px/chart_min_width_px/chart_min_height_px resolve tokens are positive and exactly equal the standards-file values (bound in chart-columns --standards, never free tokens)
- voice duration + signal + spoken-script exit 0: 5..600s, non-silent, script free of URLs/paths (backslash paths included)/ids (every lowercase catalog type id plus underscore/camel spellings included) and digit strings, numbers spelled out, with a word count matching the spoken duration
- submit note bound by manifesto-note: instance, hour, tier and active_minutes exactly equal the manifesto header/key lines, no duplicate/contradictory bound-key line in any markdown form, no extra record key, result/status if present exactly a sealed value (tier FULL or active_minutes 9999 presence-only refused)

## 5. Report + git stamp
Subject: `<instance_id> manifesto sealed`
Trailers: `Job-Type: OPS-MANIFESTO@v6` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: [MANIFESTO · <tier>] hour <hour_slice>: active <m> min, items <n>

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 60 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Numbers disagree with raw stamps: the manifesto is wrong, not the stamps; fix and re-seal, never adjust stamps.
