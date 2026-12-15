# AUD-SFX-FIND — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I4=8] negation/forged values · forged or self-contradicting record; honest workers rarely write it, wrong verdict if they do · _plan_jobs/HARDENING.archive-20261215-1835.md#L131
  > AUD-SFX-FIND v11 — provenance refusal covers state and verdict synonyms of the forbidden status and reviewer_verdict keys, because state FAILED and verdict approved beside a SUBMITTED seal exit 0 in an all-zero run while status, outcome and lifecycle FAILED in provenance and verdict, state, lifecycle and outcome FAILED in the note already exit 3 (noema queueR52, from r9, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L132
  > AUD-SFX-FIND v11 — candidates source distinctness normalises dot segments in the path, because https://b.example.org/x/../2 counts as a distinct candidate from https://b.example.org/2 exit 0 while scheme, percent-encoding, default-port, host-case, trailing-slash and fragment variants of one source already exit 3 (noema queueR52, from r9, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L130
  > AUD-SFX-FIND v11 — asset_checks.py parsers strip table, link, underscore, html, strikethrough, double-code-span and checkbox decoration plus zero-width characters and fullwidth letters, and refuse explicit-question YAML keys, before matching candidate, chosen, bound, forbidden and lifecycle keys in the candidates file, provenance, submit note and instance front matter, because table, link, checkbox, zero-width, fullwidth-letter, html, strikethrough and double-code-span chosen lines, table, link, underscore, html, zero-width and explicit asset_id lines, table, link, underscore, zero-width, html and strikethrough result FAILED lines, and table and zero-width lifecycle FAILED lines each exit 0, the table forms together in an all-zero eleven-deliverable run (noema queueR52, from r9, 2026-12-15)
