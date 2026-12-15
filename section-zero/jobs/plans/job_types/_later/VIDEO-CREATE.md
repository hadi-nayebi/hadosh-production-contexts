# VIDEO-CREATE — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L201
  > VIDEO-CREATE v10 (type change, remainder of queueR56 script fix TLDR-1812d) — pass `--config <video_config>` in deliverable 1 video-root and deliverable 3 empty-play so resolve standards_file/timing_standards bind to the config pointers in those checks too (container_checks already enforces --config path equality; script-only fix closed the rest: bound refuses a root whose standards differ from the config four-group standards pointer, video-note exact key set via decorated scan, duplicate standard ids and id-only entries refuse in video-root/bound/empty-play, reference plain token, duplicate JSON keys already refused; fabricated timing standards alone still pass deliverable 3 exit 0 and decorated note extras alone still pass deliverable 4 note_check exit 0 until the type passes --config / an exact-keys flag) (queueR56 remainder, 2026-12-15)
