# PDF-RAISE10 — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L106
  > PDF-RAISE10 v7 — pdf_raise10_check.py maker refuses duplicate bound front-matter keys in quoted, explicit-YAML, underscore, html, strikethrough, hyphenated and zero-width spellings, folds zero-width/format characters and fullwidth punctuation in claimed_by/maker_run identity comparison, and binds chain_makers to every producing instance with earlier entries targeting earlier versions of the same storyboard file (quoted claimed_by, _claimed_by_, zero-width maker_run, chain omitting run-0 all exit 0) (noema queueR51, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L108
  > PDF-RAISE10 v7 — pdf_raise10_check.py changes recognises underscore, fullwidth-colon and zero-width item/page/group tokens and lowercase, mixed-case and fullwidth citations before the exactly-one and citation checks, requires an integer page token, binds a neighbour pin dir to the pinned PDF location, and refuses zero-width-only or hardlinked-outside HADI feedback (_item:look_ _page:2_ _group:transcript_, [std:T1], page:1.9, unit-c pinned to unit-b PDF, zero-width feedback all exit 0) (noema queueR51, 2026-12-15)
experience: minor | type: PDF-RAISE10 | build-log captions override not in target_files, build not rerunnable from git | L×I=6 | parked: plans/job_types/_later/PDF-RAISE10.md
- captions override in scratch not target_files, RAISE10 build not rerunnable from git A-360 | L×I=6
- captions override in worker scratch not target_files build not rerunnable A-360 | L×I=6 (Context 0524)
readers check globbing exit1 bound to H-PDF-READER-PIN not instance defect Context 0747 | L×I=6
checks pass while class checklist unmet visually, panel codes and typed captions survive | L×I=6

- experience: minor | type: PDF-RAISE10 | builder draws P-codes caption layer cannot strip, captions override in scratch | L×I=6 | parked: plans/job_types/_later/PDF-RAISE10.md (Production 1544)
readers-check globbing + captions-scratch residual A-360 | L×I=6
