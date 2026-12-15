# BL-LIGHT-CAMERA — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L245
  > Over-refusal, minor: a YAML comment line "# score: 10" in the record exits 3 in all four record checkers, so an honest comment mentioning the forbidden key blocks sealing.
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L244
  > HTML-entity key spellings escape the duplicate/forbidden scan: &#115;core: 10, &#x73;core: 10, &#99;ritique: nice and a duplicate &#108;ens_mm: 999 line exit 0 in provenance, record-values, light-record and record-sha-full, and &#115;core: 10 and &#115;tatus: FAILED exit 0 in the submit note beside a good result, while fullwidth, combining-accent, bold, code-span, blockquote, heading, equals, decorated-critique and deep-nested-flow spellings all exit 3. A maker record/note rendered as HTML/markdown can still carry a visible score, critique, duplicate lens or contradictory status in entity form.
