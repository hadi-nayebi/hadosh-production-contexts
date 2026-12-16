# SCENE-CREATE — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L7
  > SCENE-CREATE v5 — Start section still says 'or the source records the void decision' while context says 'No recorded-void branch'; drop the void clause from Start (ravi-rev-2, 2026-12-15 19:55)
- [L3xI2=6] edge domain · background domain stops at create; fill accepts banana background · SCENE-CREATE-ravi-r7 problem 5, owner resp7 minor
  > Fix belongs to UNIT-FILL-PDF v7 bump + visual-schema decision (background {pointer,visible}); SCENE-CREATE v7 create-side void already refuses banana exit 1.
- [L2xI2=4] edge domain · setting has no domain registry to check against; mint token only · SCENE-CREATE-ravi-r7 problem 4 setting half, owner resp7
  > Park until a setting registry exists in standards; state half fixed in v7 (empty|provisional in check).
