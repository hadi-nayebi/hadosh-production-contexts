# PDF-FRESH-CHECK — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L220
  > PDF-FRESH-CHECK report accepts leading-zero panel page p01: panel line "- P1 p01 PASS: ..." against segments.json pinning P1 to page 1 exit 0 (already noted in r9 deliverable 2, never a change line; carried here so it is not lost).
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L218
  > PDF-FRESH-CHECK blind identity normalisation does not fold soft hyphen U+00AD: maker_run "run<U+00AD>1" against chain_makers [run-1, run-2] exit 0, checking its own chain, while zero-width, BOM, word-joiner and variation-selector respellings exit 1.
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L219
  > PDF-FRESH-CHECK blind identity normalisation does not fold Latin small capital R U+0280: maker_run "<U+0280>un-1" against chain_makers [run-1, run-2] exit 0, while Cyrillic ghe U+0433 and modifier letter r U+02B3 respellings exit 1.
- [L3xI1=3] stale literal · type v11 body trailer still reads `Job-Type: PDF-FRESH-CHECK@v10` (line 88, verified local + FETCH_HEAD f50276fe4); engine seal (core/jobs/jobs.py) writes @v<type_version> correctly, so harm is manual-trailer misattribution only · manifesto 2026-12-16 19:00 worker D sweep; fix at next bump owed by a run (trailer @v<version> + consider check_types trailer-version gate: 7 types stale system-wide), never alone mid-round — 4 claimable/claimed v11 instances (U9/U12 both sides) and review.v11 lock held (main-1737f) would stale
