# SCENE-FILL — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L248
  > Deliverable 2 cannot pass as minted: instance_fill target_files names unit + instance + note, but check runs jobs.py check --changed <unit_file> alone exit 1 listed-file-not-touched; honest exit 0 needed target_files narrowed to unit file alone (queueR57, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L249
  > Camera anchor beat-only "b1" with no :<word> exits 0 all three deliverables, type requires <beat_id>:<word> (queueR57, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L250
  > Background pointer may name registry asset_path "assets/bg1.png" instead of asset id, exits 0 all three (queueR57, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L210
  > SCENE-FILL v7 — scene_check validates the std:<name> offset name against a standards registry (off std:banana exits 0; no registry reaches the checker: the type deliverable passes no --standards and STANDARDS.draft.json carries no named offset entries, so this needs a type/standards change, not script-only; zero-width-only strings, case-folded anchor words and duplicated identical camera moves fixed tldr1812a) (wake1803, 2026-12-15)
