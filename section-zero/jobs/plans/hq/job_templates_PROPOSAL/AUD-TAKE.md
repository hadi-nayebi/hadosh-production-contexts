# PROPOSAL (not active) — job template AUD-TAKE
Pipeline/stage: Assets · audio take
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Generate or replace one beat take (Ravi TTS until the final run) and its word table.

## Inputs / requirements
- locked line
- loudness standard −23 LUFS / −1 dBTP

## Steps
1. Generate; per-take ASR; compute word table; loudness-normalise.
2. Machine checks only; ear issues go to EAR-FINAL, never a gate.

## Done-check
ASR word-exact; pace in band; loudness in spec; SHA in the beat compartment.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py AUD-TAKE-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 7–31 per unit (U1–U5), median 20
- Duration per job: n=84 reported 1–12, med 3; AUD cycle med 2492 (mostly waits)
- Rework: redo 6% · effective-no 20%

## Lessons baked in
- L-809 ear and atomic audio are never gates
- No clone voice until Hadi calls the final run (2026-12-13 17:32)
- L-825 retake settles on SHA
- L-835 per-take ASR
