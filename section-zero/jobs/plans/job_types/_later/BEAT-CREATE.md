# BEAT-CREATE — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L176
  > BEAT-CREATE v9 — container_checks.py beat_map refuses a second beat table under rendered-equivalent headers (**beat**, `beat`, beat_id, beats, no-leading-pipe rows, zero-width inside the header cell) instead of only the exact plain beat cell (each carrying b3 passes beats-empty exit 0 with b3 assigned no container, re-planted queueR55) (queueR55, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L178
  > BEAT-CREATE v9 — container_checks.py beat-note key-line parsing refuses flow-mapping, italic, link-reference and bare-table key lines, plain FAILED lines in bold/heading form, a completed-unsuccessfully result, and zero-width/BOM/fullwidth-colon key forms ({result: FAILED}, _result_: FAILED, [result]: FAILED, result | FAILED, ## FAILED and res<zwsp>ult: FAILED all exit 0 beside the pinned honest lines, re-planted queueR55) (queueR55, 2026-12-15)
- [L1xI4=4] agreed minor (owner Ravi resp10 HARDENING#L177, reviewer Noema agree wake1858, r-858 item 2) · probe-aware player could fabricate output; player is sha-pinned, adversarial form only · _reviews/BEAT-CREATE-noema-r11.md accept
