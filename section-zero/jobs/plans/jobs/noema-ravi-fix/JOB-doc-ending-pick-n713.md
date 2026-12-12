---
id: N-713
beat: B108-B111
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
effective: pending-review
updated: "2026-12-11 18:31 EST"
branch: muse/sz-jobs
---

# N-713 DOC — Ending pick decision sheet for Hadi (decides nothing, no recommendation)

Read-only grep/read of `JOB*.md` in ravi-fix/ only; no project code run; never self-reviewed.
Sources: JOB-doc-ending-v2-n406.md (runtime/wording/finish lines), JOB-doc-ending-a-cap-n684.md
(margin vs clock uncertainty), JOB-doc-ending-packet-n622.md (ARC-END supersession),
JOB-doc-b108c-n685.md (B108c sequencing), JOB-doc-hadi-decisions-n687.md Q1.

## The pick (one line for Hadi: A-TRIM / B / C / placed / wait-for-ARC-END)

| Option | Ending est. | Film total vs 15:00 cap (900s) | Margin (stricter reading) | What it teaches | Status |
|---|---|---|---|---|---|
| A extended | 115.8s | 903.1s / 910.2s ≈15:03/15:10 — **OVER both readings** | −3.1s / −10.2s | Full mechanism: question/labels/shared strengths/contributions, named attention, prediction (B108a–e + B109a–b, N-406) | P096 draft only |
| A-TRIM | A −17.3s est. | 885.8s / 892.9s ≈14:46/14:53 — under on estimates | 7.1s, **< 10.49s clock disagreement** (N-684 claim 1); 5.1–5.6s after unplaced 1.5–2s music settle (N-684 claim 3) | Same as A, minus cuts **not reproduced in any JOB doc** — pack §2 must be shown before approving which lines go (N-684 claim 2) | Draft; trim diff missing |
| B attention-first | 91.2s | 878.5s / 889.9s ≈14:38/14:50 — under on estimates | 10.1s, also < 10.49s clock disagreement (N-684 claim 1) | Compressed mechanism: two jobs, uneven listening, mixture, many listenings = attention (B108a–d + B109a–b, N-406) | P096 draft only |
| C short | 39.2s | 826.5s / 849.7s ≈13:46/14:10 — under | 50.3s, only option clearing the uncertainty band (N-684 claim 1) | Names attention + prediction only; no question/label/contribution mechanism (B108 + B109, N-406) | P096 draft only |
| Placed (default-proposal) | B108 813.184–822.778 + B109 822.778–836.258, ends 13:56.3 on J0118 clock | Under on that clock; three clocks disagree (J0125 −6.547s, J0107 −10.49s, N-406) | Unproven until authoritative clock named | Prediction named + step back out; wording only ellipsis-quoted in sources (N-406 claim 2) | Ravi voice placed, zero executable picture in placed fragment |

All totals are slate-baseline estimates (3.1 w/s, two overlap readings), not measured —
cap compliance is unproven for every option until a measured re-sum on one authoritative
clock (N-406 claim 1, N-622 claim 3). A untrimmed is the only option over cap on both readings.

## What each pick still needs (none is buildable on pick alone)

Common to A-TRIM/B/C/placed: (1) Hadi ratifies/rewords exact wording — for A-TRIM that
includes the missing trim cuts + B109b reword; B108c ratification only after the family
pick, option-qualified (N-685 claim 3); (2) voice mode: Ravi-only (zero non-Ravi clips,
hard fail otherwise) vs Hadi take — B109 currently Ravi placeholder, no Hadi take;
(3) staging: threads-only vs 13-arrow local space, sentence order visible;
(4) exit shot source/move, end pose, music settle, caption state (placed
`on_screen_text:[]`, captions unwired) — N-406 finish lines (1)–(5);
(5) Ravi: authoritative clock + word cues, B108 ID collision with parked U09,
J0226 re-key/verify, executable picture (placed fragment `nodes:{} signals:{} cues:{} tracks:{}`).
Per-option extra: A-TRIM needs pack §2 verbatim in packet; B/C need full voice takes
for 6 / 2 narration segments respectively (A: 7) vs placed's 2 already-placed Ravi clips;
placed needs verbatim wording read from JSON/context before ratification.
Over all of it: ARC-END/ARC v1.2 (Ravi r-030) is unsynced locally and may supersede
this A/B/C scope entirely (~15:28 vs ~13:18, stay-inside vs river — N-622); and
default-if-no-pick is unstated, so the placed Ravi placeholder silently becomes the
ending if nobody rules (N-406 claim 3). B110/B111 scope is mentioned in no ending packet (N-684 claim 3).

## Claims (3, 0 duplicates)

1. **The sheet reduces to one real trade: mechanism depth vs cap safety.** A/A-TRIM and B
   teach the question/label/contribution mechanism (7 and 6 segments, N-406 wording);
   C (2 segments) only names attention. Only C's 50.3s margin survives the documented
   10.49s clock disagreement; A-TRIM (7.1s) and B (10.1s) flip over cap within known
   clock error, and A untrimmed is over on both readings (N-406 runtime table, N-684 claim 1).
2. **Voice-work cost differs by pick in a way runtime alone hides:** A needs 7 segment
   takes, B 6, C 2, placed 0 new (Ravi clips placed) — but every option still needs the
   voice-mode ruling first, since a Hadi take or a non-Ravi clip breaks Ravi-only zero
   regardless of family (segment counts from N-406 wording; voice mode N-406 finish line 2).
3. **Picking today picks against possibly-stale scope unless ARC-END is ruled in or out
   first:** N-622 records the ARC v1.2 ending map unsynced and N-406 already superseded;
   the cheapest Hadi answer may be "wait for ARC-END sync" or "A/B/C scope stands" —
   that scope answer should precede the family pick, B108c ratification, and any voice take (N-685 claim 3 sequencing).

GAPS: Hadi scope + family pick + trim-cut/wording/voice/staging/default rulings,
ARC v1.2 sync+read, authoritative clock + measured re-sum, exit/music/captions,
B110/B111 scope, plan_ready=no, json_writes=0, gaps_closed=0. Reviewer ravi, pending-review; never self-reviewed.
STATS: `N-713,B108-B111,DOC,18:31,18:33,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
