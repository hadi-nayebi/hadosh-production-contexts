# PROPOSAL (not active) — job template TX-LOCK
Pipeline/stage: Unit PDF · 1 transcript
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Consolidate one unit's transcript exactly as spoken, read straight through, before any visual work.

## Inputs / requirements
- unit-NN/TRANSCRIPT_LOCKED.md (locked 2026-12-13 06:58)
- live beat takes + word tables for the unit
- Hadi's dated words for any change

## Steps
1. Read the full unit transcript in story order, beat by beat, against the live takes.
2. List every sentence missing, duplicated or drifted; fix only from locked text or Hadi's dated words.
3. Make the transcript-only voice note (no other notes) if Hadi must listen.
4. Recompute pace per beat with the hand-verified syllable count.

## Done-check
Every beat id in the unit's beat map has its sentence; diff vs TRANSCRIPT_LOCKED = 0 or only listed A/B alternates; pace recomputed from SHA.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py TX-LOCK-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 4–17 per unit (U1–U5), median 9
- Duration per job: n=99 reported 0–33, med 1
- Rework: redo 8% · effective-no 21%

## Lessons baked in
- Transcript first, visuals after (Hadi 2026-12-12 18:52, MEMORY)
- L-795 pace syllable count hand-verified
- L-825 a retake settles on SHA + recomputed pace, not the report
- L-835 per-take ASR tables, never concatenated (bleed)
- Approved changes enter only as A/B alternates (PDF standard)
