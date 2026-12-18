# PDF-SEG-IMAGE — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L24
  > PDF-SEG-IMAGE v6 — bind lettering text to the locked transcript words of the segment (T1) instead of any bolded string (ravi-rev-1, 2026-12-15 14:57)
- [r12-1, minor L2xI3=6, queueR197] lettering check type-checks neither side
  of axis_labels: draft "north"/false seals. Guard both sides at next
  run-exposed bump: labels must be array of strings, absent key still [].
- [r-1005, minor L3xI1=3, queueR199 agree park] type says bold markup
  added but never says which words earn bold; same input diverges
  legitimately (noema "**home** … **patrol**" vs ravi "**home** …
  patrol", R4-R pages diff one line). Skill line at next bump, no
  mechanical gate.

- plate style cohesion note | L×I=4

- four render-family cohesion risk | L×I=4

- plate family photoreal vs flat comic | L×I=4

- plate glossy photoreal vs flat comic | L×I=4

- plate cohesion P1/P2 | L×I=4

- plate family mixed workshop/dark | L×I=4
- bold-keyword placement diverges every panel, check requires only one bold span A-553 | L×I=6
