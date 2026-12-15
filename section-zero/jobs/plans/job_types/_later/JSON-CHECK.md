# JSON-CHECK — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L2×I3=6] other contract/wording · real but narrow; caught when the job runs · _plan_jobs/HARDENING.archive-20261215-1835.md#L40
  > JSON-CHECK v4 — step 2 cites V1 as "visual player-safe" but V1 is the 13-arrows rule; cite V6 / the real player-safe id (ravi-rev-2, 2026-12-15 15:00)
- [L2×I4=8] weak proof · empty_play deliverable still writes fixed /tmp/jsoncheck-unit.json and -standards.json (bound now uses per-instance dir); clobber needs two checkers inside the ~0.2 s git-show→read window; fixbind-w1 2026-12-15 · _plan_jobs/HARDENING.archive-20261215-1835.md#L39
  > JSON-CHECK v4 — bound/empty_play write fixed /tmp/jsoncheck-*.json paths; two parallel checkers clobber each other; use mktemp -d per run (ravi-rev-2, 2026-12-15 15:00)
- [L2×I3=6] weak proof · player now resolved relative to container_checks.py (not cwd) but is the working-tree player, not the blob at submitted_sha; a newer player is what live runs anyway; fixbind-w1 2026-12-15 · _plan_jobs/HARDENING.archive-20261215-1835.md#L41
  > JSON-CHECK v4 — empty_play resolves plans/context/compartment_player.js relative to cwd (working tree), not the player blob at submitted_sha; pin the player sha too (ravi-rev-2, 2026-12-15 15:00)
- [L2×I3=6] missing edge · standards_file token never bound to the VIDEO-CREATE timing_standards shape; empty-play refuses the standards draft and the unstripped TIMING_STANDARDS.json (both exit 1), false fail/stall only, never false pass; ravi r6 2026-12-15 · _reviews/JSON-CHECK-ravi-r6.md
  > JSON-CHECK v6 — bind standards_file to timing_standards at submitted_sha (exactly {schema, standards}) in instance_fill/ready_when, as BEAT-CREATE does
