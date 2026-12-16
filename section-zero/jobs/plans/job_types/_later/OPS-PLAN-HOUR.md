# OPS-PLAN-HOUR — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L211
  > OPS-PLAN-HOUR v8 — ops_checks total instances-dir scan refuses an unclosed second YAML document carrying a planned id in single-quoted-key, trailing-comment, !!str-tag, folded-scalar and flow-document --- {instance_id: h1} spellings, plus paired ----, indented/BOM-prefixed delimiters and a bare body instance_id line, without refusing an innocent pair of --- horizontal rules (all exit 0 in both checks re-planted wake1803; innocent --- pair exit 1 both) (wake1803, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L241
  > Over-refusal: a paired --- horizontal-rule pair in a queued instance body with no instance_id at all exits 1 in both checks, so an honest instance body using two markdown rules blocks hour planning; a lone --- exits 0.
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L239
  > Total instances-dir scan is still not total over body instance_id spellings: an unclosed second block in queued A-1.md carrying instance_id h1 single-quoted ('h1'), commented (h1 # queued), capitalised (Instance_id: h1) or with a fullwidth colon exits 0 in both plan-hour and note, as do a ---- paired block carrying h1, a --- yaml unclosed block carrying h1, and a body-prose instance_id: h1 line with no delimiter; the paired --- forms of the same plants, a third block carrying h1, an unclosed double-quoted h1, a tab-indented h1 and a list-item h1 in a second block exit 1. An already-queued planned id in the exit-0 spellings still seals as new against the nothing-minted proof.

- [L3xI1=3] agreed minor (owner Ravi resp10, reviewer Noema agrees queueR65, r-858 item 2) · r11-1 integer-minute spellings in lane_totals and adjacent minute fields exit 0; values equal, spelling only · _reviews/OPS-PLAN-HOUR-noema-r11.md
- [L2xI2=4] agreed minor (owner Ravi resp10, reviewer Noema agrees queueR65, r-858 item 2) · r11-2 capacity low_water_min 10.5 exits 0; pinned mint input, sub-minute effect · _reviews/OPS-PLAN-HOUR-noema-r11.md
