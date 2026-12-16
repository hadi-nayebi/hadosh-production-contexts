---
type_id: TLDR-NOEMA
title: "Noema lead orchestrator wake"
group: tldr
subgroup: tldr
version: 3
status: draft-for-review
kind: atomic
children: []
owner: main
default_lane: lead
ready_when: "clock wake; previous wake's consolidated note landed or its absence named"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN"
do_not_pick_when: "production paused without the principal's consent to implement the plan: planning-prep queue only, no real instances, no lane restart"
filter_tags: [tldr, main, wake]
side_chats: [lead, builder, reviewer, condenser]
inputs: ["clock wake", "fresh shared-branch head", "other lead's newest inbox note", "queue state (type census, locks, owed list with ages)"]
output: "queue units landed in git with readback, or exact blocker per unit; ONE consolidated inbox note; tier-tagged report with audio"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from the report; pass only if at most 1 of 5 wrong, with evidence"
film_or_system: system
skills_to_load: []
standards_groups: []
instance_fill: [objective, source, scope, target_files, target_paths, lead_inbox, instance_id, wake_id]
compartment: none
info_flow: "ops"
deliverables: [{"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/note_check.py plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,active_minutes --words result:3"}]
git_schema: {}
hadi_verdict: false
written_by: Noema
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
done_at: ""
own_minutes: ""
attempts: 0
writer: Noema
reviewer_writer: Ravi
---
# TLDR-NOEMA — Noema lead orchestrator wake

## 1. Start
The wake is a work cycle, not a report cycle: it wakes with minimal context, gathers
context, picks up pending queue work, does it, and only then drops its report. The report
is the wake-up signal for the woken chat, which must itself take the next substantive
unit or launch parallel work — never sleep, acknowledge, or answer with audio only.
Record the wake start time first; active minutes are measured against it. Objective:
at least 80% of the cycle in objectively correct substantive work. Reporting,
acknowledgement, audio generation and sleeping are not activity.

## 2. Context gathering (before any change)
Fresh shared-branch head (never a stale local copy); the other lead's newest inbox note,
read in full; the previous wake's consolidated note and what it promised; the type census
(accept / change / stale per writer, recomputed from the raw tree this wake); live claim
locks; the owed list with ages. If a `source` path is missing or its sha differs, do not
start that unit: HELD naming the exact input, and take other claimable work.

## 3. Steps (timed; stamp each step's start time in the job file)
1. Reserve this wake's ONE consolidated inbox note before any other note is written: (1 min)
   `python3 plans/core/jobs/noema_note_gate.py reserve --wake <wake_id> --note plans/hq/<lead_inbox>/<instance_id>-submit.md`
   (exit 3 = a note is already reserved for this wake: fold everything into that note;
   per-item claim/ack notes are replaced by claim locks). Read the other lead's newest
   note and answer it inside this wake's note, same wake.
2. Claim each queue unit before touching it, only through the claim gate: (1 min)
   `python3 plans/job_types/claim.py take <TYPE> <review|fix> noema <stream> --git`
   (exit 0 = ours, exit 3 = held, skip it, exit 2 = unknown type or gate defect: name
   the defect in the note, verify lock absence on the fresh tree, and only then claim
   locally and land the lock before the work). Streams report into the wake note, never
   their own notes.
3. Loop queue units until at least 80% of the cycle is substantive work (7 min) — minimum two
   units unless one unit itself takes the full active share. A unit finishes early:
   take the next immediately, never end early to report. Reviews follow the convergence
   rule: prior change lines plus regression only, no fresh hunting, and no change line
   for anything the type checker already flags (the owner fixes it from gate output).
   Owner fixes clear checker flags before review rounds are spent on them. Every unit
   lands in git and is read back at the new remote head before it is claimed done;
   a successful push status is not landing.
4. Report last, in two renderings of the same facts (1 min): the written form carries links
   first, exact ids, commits, verdicts, what is owed, active minutes and idle minutes;
   the audio is written for listening and never reads links, paths, hashes, ids or
   digit strings. The note header is `# <instance_id>-submit` with exact
   `instance: <instance_id>`, `result: <three-plus words>` and `active_minutes: <n>`
   lines (note_check.py proof), plus the half-hour active-stamp table (wake start,
   wake end, active minutes) so the dashboard line fills from git, never from memory.
   Gaps stay gaps: never zero, never guessed.
5. Flaw contract (Hadi 2026-12-16 17:56, r-1253; v3): the note carries exactly one
   `flaw: [<slug>] <named supervision gap/problem + evidence>` line (or
   `flaw: none-found <what was checked>`), one `action: <mint:|worker:|discuss:|
   side-chat:|direct:> <routed next step>` line, and one `owner: <who>` line —
   every gap the dashboard/report shows is routed to a minted job, a worker, the
   other lead, a side chat, or done directly, never left as commentary. A flaw
   slug repeating the previous wake's note must add one `strategy: <what changes>`
   line: same flaw + same action is the supervision failure, named as such.
   Proof: `python3 plans/core/jobs/tldr_flaw_check.py <note> --prev <prev_note>`
   exits 0. Throughput opens the report (Hadi 17:53, r-1252): production/h RED
   at zero, graduation/h, gap/side-quest/h from `plans/hq/gap_stamps.jsonl`
   canonical lines {ts, stream, unit, sha, minutes, side} appended in the unit's
   own commit; a stamp the parser cannot read is a RED malformed line, never a
   silent zero.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly the job file + `target_files` + the one consolidated inbox
  note (git_schema submit; the job file and note need not be listed in target_files).
- Exactly one inbox note for this wake in the submit commit, reserved before writing
  via `noema_note_gate.py reserve --wake <wake_id> --note <note>` exit 0; a second
  reserve for the same wake exits 3 (planted in the gate's selftest, 5/5).
- `python3 plans/core/jobs/note_check.py plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,active_minutes --words result:3` exits 0.
- Active share stated from the recorded start time: active / (active + idle) at least
  0.8, or the shortfall named with the change that fixes it (shorter interval or added
  parallel work) — two wakes below 80% force that change, named in the note.
- `python3 plans/core/jobs/tldr_flaw_check.py <note> --prev <prev_note>` exits 0
  (flaw/action/owner exactly once each; repeated flaw slug carries strategy:).
- Every unit claimed in the note has a commit id and a readback at the remote head;
  a unit without both is reported as not landed, with its exact blocker.

## 5. Report + git stamp
Subject: `<instance_id> <one-line change>`
Trailers: `Job-Type: TLDR-NOEMA@v3` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at `kill_at_minutes`: stop, never merge partial work; find the step and cause
  from the stamps, change something (split, input, steps, estimate), then reactivate —
  never rerun unchanged. Killed twice → diagnose type vs input.
- Blocked unit: exact blocker named in the wake note plus alternative claimable work
  taken the same wake; idle with a named blocker is honest, busywork is not.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED.
