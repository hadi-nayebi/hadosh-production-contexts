# SCHEMA-CHANGE — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] missing script · json_checks validate still missing (exit 2); schema changes are rare (Hadi yes each) and the type names the HELD honestly; plan job, not a type defect; fixbind-w1 2026-12-15 · _plan_jobs/HARDENING.archive-20261215-1835.md#L12
  > SCHEMA-CHANGE v5 — structural validation still HELD: json_checks validate mode missing (exit 2); plan job to build it with planted selftest, then add new-shape pass / old-shape refuse by structure (ravi-rev-2, 2026-12-15 14:56)
- [L3×I1=3] wording · context still says 10/10/20 while front matter is 17/20/40; kill clock reads front matter, text only misleads; fixbind-w1 2026-12-15 · _plan_jobs/HARDENING.archive-20261215-1835.md#L11
  > SCHEMA-CHANGE v5 — context says "Estimate split to 10/bucket 10/kill 20" but front matter is 18/20/40; make them agree (ravi-rev-2, 2026-12-15 14:56)
- [L2×I3=6] weak proof · migration_plan count==len(instances) only; diagnose instance-count 3 vs plan of 1 passes exit 0; a missed unit then fails bound on the old schema id downstream; fixbind-w1 2026-12-15 · _plan_jobs/HARDENING.archive-20261215-1835.md#L13
  > SCHEMA-CHANGE v5 — migration_plan instances are checked to exist, not compared to the SCHEMA-DIAGNOSE instance count/delta record; bind count to the diagnose output (ravi-rev-2, 2026-12-15 14:56)
