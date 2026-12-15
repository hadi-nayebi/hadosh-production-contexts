# OPS-LIAISON-SWEEP deep review r1 — Ravi, 2026-12-15
type: OPS-LIAISON-SWEEP v1 (written_by Noema, status draft-for-review) · read from fresh git muse/sz-jobs 7cd5b025, blob 6cd61ee5, byte-identical to the local tree
method: whole file read; both deliverable checks run against planted inputs in /tmp/rv-ops with a scratch JOBS_INST_DIR (instance LS-1 built from the type front matter, target plans/hq/liaison/sweep.md); producer_check re-run; ASSIGNMENT row 91 + phase-2 note (line 107) and the existing phase-2 drafts tldr/TLDR-LIAISON.md (Ravi) and ops/OPS-COMMS.md (Ravi) read for overlap.

## Summary
This is the generic ops shell from the scheduled run, not a lead-written type: Start/Context/Done-check/Report/Failure are the same boilerplate as OPS-INFRA-REPAIR and OPS-TLDR, and the whole job is step 2, one six-word line ("check git inbox email lanes lag repair channel"). Nothing says which inboxes, what "lag" is measured from, what counts as an open question, or what the sweep writes. A file that says `lag: unknown` passes. ASSIGNMENT line 107 says OPS-LIAISON-SWEEP is a phase-2 name where each lead writes its own liaison set; this file neither is Noema's liaison (her team, her side chats) nor generic enough to replace Ravi's TLDR-LIAISON. It also overlaps OPS-COMMS (answer the other lead's inbox + channel proof). Verdict change: rewrite as Noema's own liaison sweep with a measured lag file and a script proof, and draw the boundary with OPS-COMMS in one line.

## Steps
step 1: claim fresh-head first-commit-wins with claimed_by/claimed_at committed before work; correct as a rule and matches jobs.py claim, but names no command (`python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>`), so the first-commit-wins order is prose a worker can skip.
step 2: "check git inbox email lanes lag repair channel" in 6 minutes is four jobs in six words: read inboxes, read email, read lane state, measure lag, and repair the channel. It names no inbox path (plans/hq/inbox_ravi/, inbox_noema/, team_* briefs), no lag definition (age of the oldest unanswered note = now − note commit time, per channel), no script, no output file shape, and "repair channel" is an infra repair that belongs to OPS-INFRA-REPAIR, not a sweep. Email lead-to-lead is paused (every send carded Hadi, 2026-12-14 17:18), so "email" in the step is a channel the sweep must not touch.
step 3: seal final commit, remote readback, one-line inbox note; seal maps to jobs.py seal, but "remote readback" has no command (git fetch + `git show FETCH_HEAD:<target>` compared with the local blob), and the inbox note it writes is outside target_files, so it breaks deliverable 1 (see below).

## Deliverables (each check actually run)
deliverable 1: `jobs.py check <instance_id> --changed <target> --before-dir --after-dir` proves file scope only; planted-fail: sweep file containing only `lag: unknown` (no channel, no lag number, no questions) → `JOBS_INST_DIR=inst python3 jobs.py check LS-1 --changed plans/hq/liaison/sweep.md --before-dir b --after-dir a` printed CHECK PASS exit 0, so "lag measured; open questions listed" is unproven. Second planted-fail: the same submit commit including the required inbox note → `--changed plans/hq/liaison/sweep.md,plans/hq/inbox_noema/LS-1-submit.md` printed "unlisted file touched: plans/hq/inbox_noema/LS-1-submit.md" exit 1 — deliverables 1 and 2 cannot both pass in one commit. Third: literal tokens `check '<instance_id>' --changed '<target>'` → FileNotFoundError exit 1; `<target>` is not an instance_fill key (fill lists target_files), so jobs.py mint will refuse the surviving token.
deliverable 2: `test -f plans/hq/<lead_inbox>/<instance_id>-submit.md`; planted-fail: a whitespace-only note (`printf '   \n'`) → `test -f` exit 0. House form is `test -s` plus a non-whitespace grep, and the note must be in target_files.

## Standards
standards: standards_groups is [] so nothing is injected. A sweep reports on the production system, so structure applies: S1 (decisions live in JSON/standards, not in code or chat) is the rule the open-questions list feeds — a Hadi ruling found in a channel must route to standards (gap G1). Name structure; no transcript/audio/visual ids apply.

## Dependencies / producers
deps: ready_when "clock" and inputs ["clock"] are not a type token, so producer_check (96 types, 2 orphan ready tokens at 12:0x EST, none here) cannot see the input. That is right for a scheduled sweep, but the type must then say it is a scheduled type: cadence lives in the lead's cron and lanes.yaml, ready_when "schedule: every N min" as the retired Ravi liaison draft did. The real inputs are channel files (inbox_ravi/, inbox_noema/, team_noema/ briefs) and the OPS-COMMS instances that answer them; the sweep's open questions are consumed by OPS-COMMS (answer) and OPS-INFRA-REPAIR (transport fault). Both consumers should name OPS-LIAISON-SWEEP in their ready_when.

## Four lenses
- category: overlaps two typed jobs. OPS-COMMS answers the other lead and proves the channel; OPS-INFRA-REPAIR repairs a broken transport. A sweep should only measure and list (read-only, writes one sweep file) and mint OPS-COMMS/OPS-INFRA-REPAIR rows; drop "repair channel" from step 2.
- video-agnostic: no video names — passes. But Context injects "unit transcript/PDF context; Hadi ARC/walkthrough", which a channel sweep never reads; filter_tags carries transcript-or-pdf-ready, irrelevant here.
- compartment: `compartment: video` is wrong; a mailbox sweep touches nothing in the film hierarchy. Sibling ops types use `none`.
- information flow: info_flow ops is right. Missing flow: channel files at sha → per-channel lag (oldest unanswered note id + age in minutes) + open questions (note id, asker, what is owed, owner) → minted answer/repair rows. Today the output names none of these and nothing downstream reads it.

## Other
- role/lane: `role: builder`, side_chats [Learning, Reviews]. Side chats must be roles mapped by lanes.yaml, never team lane names; a liaison sweep that briefs the lead is role condenser (or builder) with lead as consumer.
- review_method "sample 5 claims from report" is generic; for a sweep the reviewer recomputes one channel's lag from git log and must match within 1 minute.
- relay rule (~/AGENTS.md 2026-12-15): silence on a relayed channel is not a teammate fault until relay availability is checked; the sweep should record "no relay" neutrally, never fault framing.
- duplicate-brief history: the existing liaison runs (04:15–11:44 EST) repeatedly wrote duplicate HQ pointer ids; a typed sweep needs a dedupe by note id + hash check.

verdict: change
change: rewrite as Noema's own liaison sweep (ASSIGNMENT line 107): ready_when "schedule: every N min (lead cron)", inputs = the channel paths at sha, and one line drawing the boundary — sweep measures and lists, OPS-COMMS answers, OPS-INFRA-REPAIR repairs transport
change: step 2 split into ≤3-min steps with commands: read channel files since last sweep stamp; compute per-channel lag (now − commit time of oldest unanswered note); list open questions (note id, asker, owed, owner); mint OPS-COMMS / OPS-INFRA-REPAIR rows for each; drop email (paused) and "repair channel"
change: deliverable 1 becomes the sweep file checked by a script (e.g. `python3 plans/hq/liaison_check.py <sweep_file> --channels <list>`) that refuses a missing channel, a non-numeric lag, a lag that disagrees with git log by >1 min, and a duplicate note id; keep jobs.py check with target_files resolved (no bare <target>)
change: inbox note into target_files and checked with `test -s` plus a non-whitespace grep so scope and note checks pass in one commit
change: compartment none; standards_groups [structure]; drop transcript/PDF/ARC from Context and transcript-or-pdf-ready from filter_tags; side_chats as roles only
change: review_method: reviewer recomputes one channel's lag from git log; relay silence recorded as "no relay", never as fault
