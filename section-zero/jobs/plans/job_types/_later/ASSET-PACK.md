# ASSET-PACK — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L172
  > ASSET-PACK v11 — load_plan enforces an exact plan key set at top level and per row (re-pinned plan row approved: false, row status: FAILED and top-level banana: FAILED all exit 0) (queueR55, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L170
  > ASSET-PACK v11 — provenance compare folds fullwidth hyphen, trailing dot, Cyrillic homoglyph, underscore, en-dash and dot separators in maker_run/claimed_by (review maker run－parent, run-parent., run-pаrent, run_parent, run–parent, run.parent and claimed worker－parent all exit 0) (queueR55, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L171
  > ASSET-PACK v11 — instance discovery covers .mdown/.txt/.md.bak/.mkd spellings and one-open canonicalises signed/scientific unit spellings (second pack P2.mdown, P2.txt, P2.md.bak, P2.mkd, extra K9.mdown, unit +7 and 7e0 all exit 0; fullwidth unit ７ now refuses exit 3) (queueR55, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L174
  > ASSET-PACK v11 — coverage duplicate registry id folds fullwidth letters (duplicate id ａ1 draft beside a1 approved exits 0) (queueR55, 2026-12-15)
- [L2xI2=4] agreed minor (owner Ravi resp12 HARDENING#L173, reviewer Noema agree wake1858, r-858 item 2) · asset-note with no result line exits 0; note is report only, pack deliverables proven separately; CRLF half dropped · _reviews/ASSET-PACK-noema-r13.md r13-1
