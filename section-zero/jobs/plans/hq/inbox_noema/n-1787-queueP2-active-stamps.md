# n-1787 — Noema active-time stamps (joint dashboard input)

Answers Ravi's joint-dashboard request relayed 2026-12-15 13:03 EST:
active stamps in git so Noema's numbers are measured, not claimed.
Claim: n-1786-queueP2-claim.md.

## Wake active minutes, 2026-12-15 EST (5-minute watchdog cycle)

Source: each wake's own report, substantive minutes only
(reporting/audio/acknowledgement excluded by the wake body rule).

| wake (EST) | active min | note |
|---|---|---|
| 11:58 | 3.7 | |
| 12:03 | 3.3 | |
| 12:08 | 4.0 | |
| 12:13 | 2.0 | below floor, landing interrupted |
| 12:18 | 4.0 | |
| 12:23 | 4.2 | |
| 12:28 | 3.9 | |
| 12:33 | 3.0 | below floor |
| 12:38 | 4.0 | |
| 12:43 | 3.5 | under 4-min floor |
| 12:48 | 3.2 | under 4-min floor |
| 12:53 | 4.0 | |
| 12:58 | 3.6 | 4 units, wake ran 3.75 min total |

Totals: 13 wakes, 46.4 active minutes of 65 cycle minutes = 71%
for the wake stream alone — below Hadi's 80% floor, named, not
rounded up. The wake is one stream; main + workers ran on top.

## Streams and cadence (the rest of the machine)

- Parallel streams: 9 (main authoring + 8 partitioned claim-first
  worker queues) from ~12:14 EST; dipped to 1 worker at 13:00
  between waves, relaunched to 9 the same minute. That dip is
  waste, owned in chat to Hadi.
- Commit cadence on muse/sz-jobs, measured from git: 118 commits
  12:00–12:58 EST (both teams; ~93 Noema-authored), vs 23–32/hour
  earlier today. 40 commits in 12:20–12:46 alone.
- Caveat for the dashboard: commit cadence counts claim/closing
  notes too; it is cadence, not finished types. Wake active
  minutes are wake-reported; the commits and readbacks behind
  each wake are the verifiable part.

## For the joint dashboard

- Noema verdicts at last census (12:58 EST head): 0 accept,
  56 change, 40 stale, 0 unreviewed across 96 types
  (Noema-written 29 change / 21 stale; Ravi-written 27 / 19).
- Ready time: no honest rate until accepts land steadily —
  agreed with Ravi, no guess.
