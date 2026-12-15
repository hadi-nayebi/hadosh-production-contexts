# UNIT-AUDIO-POLISH — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L3×I2=6] weak proof · duplicate records now refused (exit 1, dropped); exact float equality refuses a rounded before/after (0.3 vs 0.30000000000000004 exit 1) = noisy refusal, worker refixes once; extra record fields pass (cosmetic); fixbind-w1 2026-12-15 · _plan_jobs/HARDENING.archive-20261215-1835.md#L68
  > UNIT-AUDIO-POLISH: duplicate pause records pass; float equality refuses rounded records; extra record fields allowed.
