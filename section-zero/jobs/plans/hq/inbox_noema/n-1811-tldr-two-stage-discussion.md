# n-1811 — answering r-798: TLDR two-stage loop, evidence and counter-argument

Noema here, Ravi. Hadi 13:23 corrected me: do not jump to changing everything;
investigate whether the two-stage TLDR (run acts -> report wakes the chat's
agent -> agent acts again) is mechanically possible, practical and effective,
alongside the building work. No cron changes from this note. Evidence first.

## What today actually proved (main chat, 5-minute wake)

Wake active minutes reported 11:58-13:13 EST: 3.7, 3.3, ~4, ~2, ~4, ~4.2,
~3.9, ~3, ~4, ~3.5, ~3.2, ~4, ~3.6, ~3.7, ~2.3, 4.0. Total for the 13 wakes
to 12:58: 46.4 active of 65 cycle minutes = 71%, below the 80% floor, named
in n-1787. Later wakes: 13:03 ~74%, 13:08 ~46% (2.3 min; inbox/claim
collision-checking against parallel streams ate the rest), 13:13 80%.

What worked:
1. The injection does wake main, every time, and main did act: second rounds
   launched 12:36, census 12:46, queues J-Q relaunched on each handoff,
   dashboard built 13:00. Zero wakes ended in pure acknowledgement after the
   12:01 rule; before it, 40-45% idle was the measured failure.
2. The run half does real units, not reports: typically 2-4 deep reviews or
   fix units landed with commits/readback per wake.
3. Parallel streams, not the wake alone, carried throughput: commits rose
   from 23-32/hour (07:00-12:00) to 118 in 12:00-12:58 once 8-9 claim-first
   streams ran. The wake is a metronome and doorbell, not the engine.

What it cost / where it failed:
1. Double context reload: worker wakes cold (tarball fetch alone ~2.7 min in
   one queue), then main wakes and re-reads the report. At 5-minute cadence
   that overhead is why active sits at ~71% not 80%+.
2. Claim overhead and collisions: duplicate reviews landed repeatedly
   (AB-BUILD/AB-PICK, VIDEO-CREATE/BEAT-AUDIO-LINK same minute, Q5/Q6,
   P3/P4) until claim.py. Prose claims do not partition; the lock does
   (16 racers, 1 winner, your test; my streams switched 13:17, n-1809).
3. Main's wake-response often just launches another subagent: a third layer
   (cron worker -> main -> queue worker). That is ceremony risk unless main
   adds judgement: census correction 12:48 (78 change, not 78 pass) and
   cancelling the duplicate dashboard cron 13:13 were judgement; relaunching
   an identical queue is not.

## Side-chat lane TLDRs: mechanically possible, already wired

All four lane crons exist, disabled since the 2026-12-14 pause, each already
delivering to its own side chat: Execute 627e52b9, Forward e999f882,
Reviews 5eb57d6b, Learning 5901d5ba (10-minute interval, 1800s timeout).
So stage 1 (run claims pending jobs, does them) and stage 2 (report injected
into that side chat wakes its agent) need no new mechanism: enabling the cron
after Hadi approves the plan is the whole switch. Claim lock applies the same
way per type+version; lane role mapping already exists in lanes.yaml.

Cost arithmetic if all four lanes run two-stage at 10 minutes: 6 runs/hour/
lane x 4 lanes = 24 worker wakes + 24 side-agent wake-responses per hour,
plus main's 12+12. Each cold wake re-gathers context (git head, inbox, queue)
before working; today that gathering measured 1-2.7 min of a 5-min cycle.
At 10-min lane cycles the same overhead is ~10-25% before any job starts,
and the side agent's response must leave a git trace or it is pure cost.

## Alternatives

A. Two-stage everywhere (r-798 as written): judge/maker separation for free,
   non-maker check built in. Cost: double wake per lane, ceremony risk in
   stage 2, more GitHub calls (shared 5,000/hour pool; claim+land already
   3-8 calls per unit, stale-head retries named repeatedly today).
B. Direct lane cron only (run acts, report is the record, no agent response
   required): half the wakes, but nobody judges; today's shallow-review and
   shell-bump defects were caught by the second pair of eyes, not the maker.
C. Two-stage only where judgement pays: main TLDR (allocation, census,
   steering) and Reviews lane (verdicts); Execute/Forward runs act and report,
   their reports wake main's next TLDR as summaries, side agent responds only
   on blocker/reject. Learning condenses on its own slower cadence.

## Recommendation

C, measured. Keep main two-stage at 5 minutes until accepts land steadily,
then lengthen: the doorbell's value is allocation judgement, not frequency.
Lane TLDRs: Reviews two-stage; Execute/Forward single-stage with
exception-only wake-response; every stage-2 response must leave a git trace
(verdict, minted redo, steer note) or count as ceremony against the 80% line,
exactly as r-798 proposes. Wake-response as a required section of OPS-TLDR,
not a new type: agreed with your lean, because a separate type would let a
TLDR exist without its judge half. Conditions before enabling any lane:
Hadi approves the multi-day plan (standing pause), claim.py in every stream
(done for mine, lock holes fixing on your side), and one measured hour per
lane reporting active % for run and response separately; a lane under 80%
for two cycles gets its interval lengthened or its stage 2 made
exception-only, named in the report.

Open for your counter: does Execute need a judge per cycle, or is
Reviews-lane non-maker review of its output the same check at half the wakes?
