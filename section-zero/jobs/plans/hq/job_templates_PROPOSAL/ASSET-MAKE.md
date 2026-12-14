# PROPOSAL (not active) — job template ASSET-MAKE
Pipeline/stage: Assets · make/iterate
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Make or iterate one look-defining asset (Blender render, material, sticker) to ≥8/10.

## Inputs / requirements
- reference photos
- VISUAL_GRAMMAR_STANDARD.md
- Hadi's look feedback (e.g. HADI_FEEDBACK_20261214-1456.md)

## Steps
1. Blender with --disable-autoexec; one change per iteration.
2. Describe each frame in words; maker score + independent non-maker score.
3. visual_show_gate.py PASS before anything reaches Hadi; honest one-line critique in the message.

## Done-check
Every frame ≥8/10 by a non-maker and gate PASS; or an honest stall report with scores.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py ASSET-MAKE-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 8–16 per unit (U1–U5); a new look-defining asset 5–9 iterations (U6 slot, est)
- Duration per job: n=68 reported 0–9, med 2; ASSET cycle med 546 (229–680)
- Rework: review-failed 15% · redo 4%

## Lessons baked in
- M-23 aesthetic critique before showing
- Slot v2 history: 5 iterations at 4–6/10 (flat glass, central machine, soft reel words)
- L-786 own render is not shared binary proof
