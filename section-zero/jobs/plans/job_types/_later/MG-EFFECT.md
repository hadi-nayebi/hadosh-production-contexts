# MG-EFFECT — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] fill mapping · jobs.py mint refuses an unfilled token, so no wrong value can seal; a minter that matches by name stalls once and maps it · fix-bind w2 Ravi 2026-12-15 (re-verified on current file; was FINDING_QUALITY §7 DO NOW candidate, HARDENING.archive-20261215-1835.md#L44)
  fill pulse_spacing_min_s vs standard key pulse_min_spacing_s (V15): the mapping is not stated anywhere in the type (grep -c 'pulse_min_spacing_s|V15' MG-EFFECT.md = 0, exit 1); step 1 says only 'resolve every placeholder from plan row/standards'; blend_allowlist vs effect_blend_allow (V28) is likewise unstated (MG-EFFECT v4)
