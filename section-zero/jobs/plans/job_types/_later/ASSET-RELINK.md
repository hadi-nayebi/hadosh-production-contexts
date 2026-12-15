# ASSET-RELINK — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L191
  > ASSET-RELINK v13 — check-all-held binds config rows and held_on naming (duplicate unit-07 config ids with unit-07 pointing at units/evil.json, held_on unit-02 excluded and unit-02: not missing all exit 0) (queueR56, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L189
  > ASSET-RELINK v13 — leaf proof reads raw bytes and quotes the eq token (whole-file CRLF conversion of the after file exits 0 under diff-scope --byte; honest leaf "123" against verbatim token 123 exits 1) (queueR56, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L190
  > ASSET-RELINK v13 — registry-swap binds entry identity to this relink (zero-width, Cyrillic-homoglyph, trailing-dot and underscore duplicate draft entries, new entry unit unit-99, and old and new sharing one asset_path and asset_sha256 all exit 0) (queueR56, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L192
  > ASSET-RELINK v13 — asset_checks note binds the result value to the swap (result: swapped evil for banana at /elsewhere, reversed swapped new1 for old1, NBSP-spelled evil result and swapped; new_asset: evil embedded key all exit 0) (queueR56, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L193
  > ASSET-RELINK v13 — front-matter and source-pin reader folds decorated spellings (second source pin with zero-width or NBSP in the basename at a newer sha, zero-width claimed_by duplicate and body lifecycle: FAILED with claimed_by: evil all exit 0) (queueR56, 2026-12-15)
