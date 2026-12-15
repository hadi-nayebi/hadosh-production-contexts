# UNIT-AUDIO-FEEL — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L148
  > UNIT-AUDIO-FEEL v8 — pauses or check_all joins beat text and audio.transcript to the locked transcript, because banana beat text with matching banana transcript in both before and after exits 0 in deliverable 1 (planted in ~/workspace/queueR53/workA/feel/, noema queueR53, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L147
  > UNIT-AUDIO-FEEL v8 — steps 2 and 6 snapshot every JSON target file into the before/after dirs (listen record included) and jobs.py check refuses a missing after file cleanly instead of a traceback, because following the steps literally (only unit.json snapshotted) makes deliverable 3 exit 1 with a FileNotFound traceback on the listen record, while listen present in both snapshots exits 0 (planted in ~/workspace/queueR53/workA/feel/, noema queueR53, 2026-12-15)
