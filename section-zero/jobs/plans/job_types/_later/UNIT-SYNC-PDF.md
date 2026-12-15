# UNIT-SYNC-PDF — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L1×I3=3] weak proof · empty scenes + empty ids + {} map passes panel_order exit 0, but real PDFs have panels and the type is HELD until pdf_checks panel-diff exists (probe exit 2); child_types vs child_types_json and note-vs-diff binding are mint/cosmetic; fixbind-w1 2026-12-15 · _plan_jobs/HARDENING.archive-20261215-1835.md#L66
  > UNIT-SYNC-PDF: child_types vs child_types_json consistency; empty panels+scenes+{} map passes D1; note result unbound to diff values.
