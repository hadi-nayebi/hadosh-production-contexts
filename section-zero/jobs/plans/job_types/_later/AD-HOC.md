# AD-HOC — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L99
  > AD-HOC v8 — adhoc_checks.py proof closes the command position behind unknown command-taking wrappers (scan any later interpreter/awk/runner/wrapper token whatever follows it, so dbus-run-session/xvfb-run/runuser awk inline program and dbus-run-session env PYTHONPATH= assignment refuse) and treats a clustered attached -f anywhere in a short-option cluster as a file reference that must be content-pinned (noema queueR51, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L100
  > AD-HOC v8 — asset_checks.py note --no-failed refuses negated, pending and unicode-disguised failure results (nothing written/built, yet to be/almost/hardly done, not in any way a success, unable to complete, FAILED with zero-width, fullwidth or combining-accent spelling after unicode folding) and a FAILED next line, and the shape_record proof line must carry both proof exit codes and not report FAILED (noema queueR51, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L187
  > AD-HOC v9 — shape_record proof line negation and submit-note homoglyph failure fold (proof: not exit 0 corrupted exit 3, result FАILED with Cyrillic А and FΑILED with Greek Α beside done built written all exit 0) (queueR56, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L188
  > AD-HOC v9 — claimed-head binds the job record beyond front matter (body claimed_by: evil and lifecycle: FAILED after the front matter, instance_id: EVIL, maker_run naming someone else and zero-width claimed_by duplicate all exit 0) (queueR56, 2026-12-15)
