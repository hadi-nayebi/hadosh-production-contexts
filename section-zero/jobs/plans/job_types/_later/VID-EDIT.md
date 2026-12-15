# VID-EDIT — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L200
  > VID-EDIT v9 — REMAINDER after tldr1812c script fix (strict exact key set + folded dups + FAILED, provenance/record-values unbound approved/speed/verdict/reviewer/timing + FAILED, colour-MAE segment-match, SAR refusal in dims/segment-match, BOM/CRLF honest record+note all landed in asset_checks.py): provenance/record-values still accept an arbitrary extra key (banana: yes exit 0) because their invocations name no exact key set, and the submit note still accepts banana: yes and negated/trailing-negation result values (result: not done never submitted; result: edited successfully? no clip absent entirely, both exit 0) — closing these needs a type-file deliverable-command change (exact-key-set flag on provenance/record-values, --exact-keys --no-failed on the hq_note note command), which bumps the version and reopens review; edit-record-strict already refuses every extra record key, so no VID-EDIT instance can seal with one (queueR56 remainder, 2026-12-15)
