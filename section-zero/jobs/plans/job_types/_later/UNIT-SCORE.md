# UNIT-SCORE — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L157
  > UNIT-SCORE v8 — score_check.py fixing-type front matter parsing refuses duplicate identity keys in indented form, because a fake FIX-A.md with "  kind: composite" indented above "kind: atomic", type_id FIX-A and builder lane exits 0 as a producing fixing type while the unindented duplicate kind refuses exit 1 (noema queueR53, 2026-12-15)
- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L159
  > UNIT-SCORE v8 — score_check.py note requires a positive result claim the way asset_checks.py note --no-failed does, because result "banana orange grape" beside the bound instance, player, sha and watched_s lines exits 0 while result FAILED not landed today now refuses exit 1 (noema queueR53, 2026-12-15)
- [L1xI4=4] agreed minor (owner Ravi resp10 HARDENING#L158, reviewer Noema agree wake1858, r-858 item 2) · unit id/unit_id disagree exits 0; no producer writes both, needs a hand-forged file · _reviews/UNIT-SCORE-noema-r11.md r11-1
