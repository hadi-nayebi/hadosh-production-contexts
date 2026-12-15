# VID-BLENDER-RENDER — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L204
  > VID-BLENDER-RENDER v9 — dims (minimum and --exact) proves displayed size, refusing sample_aspect_ratio other than 1:1 and rotation metadata (r8 hole re-planted queueR56: stored 640x360 SAR 2:1 clip displayed 1280x360 passes deliverables 2, 3 and 13 exit 0) (queueR56, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L205
  > VID-BLENDER-RENDER v9 — render-record counts clip frames exactly against end-start+1 instead of duration tolerance alone (r8 hole re-planted queueR56: 74-frame and 76-frame clips exit 0 against minted range 1-75 at 25fps) (queueR56, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L206
  > VID-BLENDER-RENDER v9 — clip checks prove exactly one video stream, or dims/duration read every video stream (queueR56 one-layer-out: two-video-stream clip 640x360 plus 320x180 passes dims --exact and duration exit 0, second stream invisible) (queueR56, 2026-12-15)
- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L207
  > VID-BLENDER-RENDER v9 — quote deliverable 7's --pattern value in the type check so the verbatim command runs under sh (queueR56: unquoted pattern with parentheses and semicolons breaks shell syntax exit 2; quoted, honest record exit 0 and render_seconds 361 exit 3) (queueR56, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L202
  > VID-BLENDER-RENDER v9 — asset_checks record/note key scanning folds html, zero-width, fullwidth and explicit-YAML key spellings, or the render record gets an exact key set with score/approved/verdict forbidden and deliverable 14 gains --no-failed --exact-keys (r8 holes re-planted queueR56: html camera duplicate camZ, extra score/approved, decorated verdict FAILED pass deliverables 6 and 7 exit 0; note result FAILED render crashed badly passes deliverable 14 exit 0) (queueR56, 2026-12-15)
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L203
  > VID-BLENDER-RENDER v9 — range-disjoint compares sibling blend_sha case-insensitively and refuses a same-blend sibling whose frame_range does not parse instead of skipping it (r8 holes re-planted queueR56: overlapping same-camera sibling with uppercase blend_sha exit 0, spaced-range 50 - 60 sibling exit 0; leading-zero 050-060 sibling correctly refuses exit 3) (queueR56, 2026-12-15)
