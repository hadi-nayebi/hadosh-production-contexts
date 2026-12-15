# LIVE-PROMOTE — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I2=4] weak proof · the same check re-curls the live sha endpoint and page at check time, so a stale fetched_at alone cannot seal a wrong sha · fix-bind w2 Ravi 2026-12-15 (re-verified on current file; was FINDING_QUALITY §7 DO NOW candidate, HARDENING.archive-20261215-1835.md#L52)
  fetched_at only checked 'not after now'; a record with fetched_at 2020-01-01 passes that fragment (exit 0); bound it to >= claimed_at (LIVE-PROMOTE v6)
- [L2×I3=6] missing std · S20 live_proof now exists (proposed, fix-bind w2); the context still says 'live-proof key' without naming it, so a strict minter can stall · fix-bind w2 Ravi 2026-12-15 (re-verified on current file; was FINDING_QUALITY §7 DO NOW candidate, HARDENING.archive-20261215-1835.md#L53)
  name the standard key literally in context: structure S20 live_proof (LIVE-PROMOTE v6)
