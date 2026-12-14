# PROPOSAL (not active) — job template LIVE-PROMOTE
Pipeline/stage: Video · staging → live
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Promote one reviewed staging package to live after cut parity.

## Inputs / requirements
- reviewed staging package
- ChatGPT cut frames at the same seconds
- live_promote.py + scene_load.js

## Steps
1. Side-by-side at the same seconds: camera, look, 3D ≥ cut, as a named review row.
2. live_promote.py load-tree gate; verify fresh heads byte-identical after push.

## Done-check
Live head == staging package; scene_load.js loads it; parity row effective-yes.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py LIVE-PROMOTE-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 1 parity review + 1 promote + 1 verify = 3 per package (est; 3 promotions in history)
- Duration per job: not measured
- Rework: PROMOTE-U04 needed a -R (1 of 2)

## Lessons baked in
- A stretch below the cut never goes live
- M-04 never promise a push/deadline no lane owns
- M-09 partial fetch is not a live failure — re-fetch before claiming
