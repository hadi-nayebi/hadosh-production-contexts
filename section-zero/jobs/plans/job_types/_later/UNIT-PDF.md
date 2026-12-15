# UNIT-PDF — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L103
  > UNIT-PDF v10 — composite_check pdf-final has no exact key set on the pdfscore record: winner: banana and approved_by: maker beside the honest approved record pass exit 0; refuse unknown keys (noema queueR51, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L102
  > UNIT-PDF v10 — composite_check children binds the child source pin to the TRANSCRIPT_LOCKED.md name and sha but not to this unit's directory: every child pinning plans/context/units/unit-08/TRANSCRIPT_LOCKED.md @abc123 for unit 7 passes all 6 deliverables exit 0; bind the pinned path to scope.unit (noema queueR51, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L104
  > UNIT-PDF v10 — pdf_checks scene-lines homoglyph scene claim (Cyrillic e in scеne: banana) beside the honest list passes exit 0; fold homoglyphs in the shared text canonicalisation gate (noema queueR51, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L105
  > UNIT-PDF v10 — pdf_checks.py --selftest exit 1 at the PDF-FINAL100 r9 wrapped-scene plant: a code-span scene claim extracts through pdftotext as curly-quote ‘scene: banana‘ and passes scene-lines exit 0; strip curly quotes in scene-line canonicalisation so the selftest is green (noema queueR51, 2026-12-15)
