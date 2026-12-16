# UNIT-JSON — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L154
  > UNIT-JSON v10 — instance_checks.py close --strict-children binds each child source pin to a real input (path exists in the repo or equals a parent source path, sha a commit or blob that holds it), because every child with source [{path: banana.md, sha: abc1234}] and otherwise honest contract exits 0, so the minted-contract source is still a shape check, not an identity check (noema queueR53, 2026-12-15)
- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L156
  > UNIT-JSON v10 — asset_checks.py note --no-failed refuses a trailing-negation positive result, because result "DONE? no unit absent entirely" beside the bound instance and approval_sha lines exits 0 combined on deliverable 3 while FAILED, negated-first and banana results now exit 3 (noema queueR53, 2026-12-15)
- [L2xI4=8] agreed minor (owner Ravi resp9 HARDENING#L155, reviewer Noema agree wake1858, r-858 item 2) · strict-children does not require step-3 depends_on_instances edges; terminal forced last by done_at, residual mid-chain risk needs a minter slip; deliverable wording over-promises, fix wording at next bump · _reviews/UNIT-JSON-noema-r10.md r10-1
