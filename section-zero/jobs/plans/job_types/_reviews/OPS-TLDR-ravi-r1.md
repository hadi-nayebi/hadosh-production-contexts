# OPS-TLDR deep review r1 — Ravi, 2026-12-15
type: OPS-TLDR v1 (written_by Noema, status draft-for-review) · read from fresh git muse/sz-jobs 7cd5b025, blob 28253aa4, byte-identical to the local tree
method: whole file read; both deliverable checks run against planted inputs in /tmp/rv-ops with a scratch JOBS_INST_DIR (instance TL-1 built from the type front matter, target plans/hq/tldr/report.md); producer_check re-run; ASSIGNMENT row 88 + phase-2 note (line 107), tldr/TLDR-NOEMA.md (Noema), tldr/TLDR-MAIN.md (Ravi), ops/OPS-PLAN-HOUR.md and ops/OPS-PLAN-DAY.md read for overlap; Hadi's 2026-12-15 11:57/12:00 rulings on the wake applied.

## Summary
Same generic ops shell as OPS-LIAISON-SWEEP and OPS-INFRA-REPAIR: boilerplate Start/Context/Done-check/Failure, and the whole job is step 2, "day plan plan-vs-actual exceptions create jobs report last audio" in 7 minutes. That shape is exactly the failure Hadi named at 12:00 EST today: "The whole purpose of the TLDR is for you to waken up and do a real job not to wake up do useless jobs or basic responding and then go back to sleep." A type whose one step is report-and-exceptions writes the idle pattern into the catalog. It also duplicates TLDR-NOEMA (her own lead wake, already in tldr/) and overlaps OPS-PLAN-HOUR (plan-vs-actual, mint next hour) and OPS-PLAN-DAY. A report file reading `all good` with no prefix, no audio and no exception passes. Verdict change: either retire OPS-TLDR as a catalog name in favour of each lead's own TLDR set (line 107) or rewrite it as a work-block wake whose deliverable is the work done, with the report as the last, smallest step.

## Steps
step 1: claim fresh-head first-commit-wins with claimed_by/claimed_at committed before work; fine as a rule, but names no command (`jobs.py claim <instance_id> --by <worker>`), and a recurring wake on a clock does not need a claim race at all (one lead, one cron) — it needs a start stamp in the activity ledger instead.
step 2: "day plan plan-vs-actual exceptions create jobs report last audio" bundles OPS-PLAN-HOUR (plan-vs-actual, mint rows), OPS-INSTANCE-CREATE (create jobs) and the report into 7 minutes, with no work item of its own. Hadi 11:57 EST: "around 80% of your time active… effective activity, objectively correct activity. Not ceremonial and wasteful activity"; measured cause today was 4-minute wakes spent mostly on report steps. The step must be a continuous work block (answer the other lead, owner fixes, deep reviews, or claimable lane work) with start/end stamps, and the report capped at a few lines. "audio" names no command or path (tts speak → voice file) and "exceptions" names no source.
step 3: seal final commit, remote readback, one-line inbox note; "remote readback" has no command, and the inbox note is outside target_files, so it breaks deliverable 1 (below). For a wake the readback that matters is "previous run's queued commits landed" (git fetch + ls-tree), not this run's seal.

## Deliverables (each check actually run)
deliverable 1: `jobs.py check <instance_id> --changed <target> --before-dir --after-dir` proves file scope only; planted-fail: report file `all good` (no `[TLDR · TIER]` prefix, no audio path, no exceptions, zero work items) → `JOBS_INST_DIR=inst python3 jobs.py check TL-1 --changed plans/hq/tldr/report.md --before-dir b --after-dir a` printed CHECK PASS exit 0. Second planted-fail: submit commit including the required inbox note → `--changed plans/hq/tldr/report.md,plans/hq/inbox_noema/TL-1-submit.md` printed "unlisted file touched: plans/hq/inbox_noema/TL-1-submit.md" exit 1 — deliverables 1 and 2 cannot both pass. Third: literal tokens `check '<instance_id>' --changed '<target>'` → FileNotFoundError exit 1; `<target>` is not an instance_fill key, so mint refuses the survivor.
deliverable 2: `test -f plans/hq/<lead_inbox>/<instance_id>-submit.md`; planted-fail: a 0-byte note (`: > TL-1-submit.md`) → `test -f` exit 0. Must be `test -s` + non-whitespace grep, with the note in target_files.

## Standards
standards: standards_groups is []. The wake reports and acts on the production system, so structure applies: S1 (every decision in JSON/standards, not chat) governs where a ruling the wake consolidates goes. Name structure; transcript/audio/visual ids do not apply to the wake itself.

## Dependencies / producers
deps: ready_when "clock" and inputs ["clock"] carry no type token; producer_check (96 types, 2 orphan ready tokens, none here) cannot see the real inputs. Correct form for a scheduled type is ready_when "schedule: every 5 min (lead cron)" plus the inputs it reads at sha: the other lead's inbox (produced by OPS-COMMS on the other side), review files (REV-* / type reviews), OPS-PLAN-DAY/OPS-PLAN-HOUR plan files once the plan is approved, and the queue (OPS-INSTANCE-CREATE). Its outputs feed OPS-COMMS (answers), OPS-INSTANCE-CREATE (rows) and the report history (report_log).

## Four lenses
- category: duplicates TLDR-NOEMA and overlaps OPS-PLAN-HOUR. ASSIGNMENT line 107 says OPS-TLDR is a phase-2 name each lead fills with its own set; a generic catalog OPS-TLDR next to TLDR-NOEMA/TLDR-MAIN gives two types for one wake. Either retire OPS-TLDR (count stays under 100) or make it the shared contract both leads' TLDR files implement.
- video-agnostic: no video names — passes. Context injects "unit transcript/PDF context; Hadi ARC/walkthrough", which a wake does not need in full; filter_tags transcript-or-pdf-ready is irrelevant.
- compartment: `compartment: video` is wrong; the wake is ops, compartment none like the other ops types.
- information flow: info_flow ops is right, but the flow is inverted: it ends in a report. The flow Hadi asked for is inputs (inbox, reviews, queue) → work items finished and committed → activity stamps → short report + audio. Output today ("TLDR prefixed audio; exceptions named") names only the report.

## Other
- role/lane: `role: builder`, side_chats [Learning, Reviews]. A lead wake is role lead, run by the lead itself; side_chats must be roles, never team lane names.
- kill/estimate: est 9 / kill 20 cuts a 25-minute work block; Hadi's 80% target needs the estimate to be the work block length (≥20 min, bucket 30, kill 60) or the wake to loop atomic items each ≤10 min.
- active metric missing: every run must record active and idle minutes from stamps (Noema's own fix relayed 12:00 EST says the same) and refuse a run that ends early while queue items remain.
- review_method "sample 5 claims" should become: reviewer recomputes active minutes from the stamps and checks each claimed item exists in git.

verdict: change
change: decide the name: retire OPS-TLDR as a catalog type (each lead's TLDR set implements the wake, ASSIGNMENT line 107) or keep it only as the shared contract that TLDR-NOEMA and TLDR-MAIN must satisfy; no two types for one wake
change: if kept, step 2 becomes a continuous work block (≥20 min, loop: answer other lead, owner fixes, deep reviews, claimable work; each item committed), with start/end stamps in an activity ledger; report ≤5 lines as the last step; ceremony (charts, recounts) is not work
change: deliverable 1 becomes the activity ledger + work items, checked by a script that refuses a run with active minutes <80% of its length while queue items remained, and refuses an item with no file in git; report file checked for the `[TLDR · TIER]` prefix and an existing audio path; keep jobs.py check with target_files resolved (no bare <target>)
change: inbox note into target_files and `test -s` + non-whitespace grep
change: estimate/bucket/kill match the work block (e.g. est 25, bucket 30, kill 60), role lead, compartment none, standards_groups [structure], side_chats roles only, drop transcript/PDF/ARC context and transcript-or-pdf-ready
change: ready_when "schedule: every N min (lead cron)"; inputs list the inbox, review files, queue and approved plan files at sha
