---
id: N-511
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: 2026-12-11T17:49-05:00
branch: muse/sz-jobs
---

# N-511 — False-clean census: plans/context/B*.md

Method: read-only frontmatter grep of `~/workspace/section-zero/sz-jobs/section-zero/jobs/plans/context/B*.md` (131 files). No project code run. False-clean = `gaps_open: 0` AND (`sources_read: 0` OR `plan_ready: no`).

## Claims (max 3, 0 duplicates)

1. **53/131 files are false-clean, and that is 53/53 (100%) of all `gaps_open: 0` files** — every one has BOTH `sources_read: 0` AND `plan_ready: no` (not just one). Beats: B001–B010, B016–B020, B040, B051–B060, B071, B074–B087, B092–B097, B099, B102, B105–B108. Example verified by eye: B001 frontmatter `plan_ready: no / gaps_open: 0 / sources_read: 0`.
2. **Zero files are plan-ready**: `plan_ready` = no 93, absent 38, yes 0. The 38 absent (e.g. B061, no frontmatter at all) are unauditable by frontmatter, so the false-clean count understates unreadiness — they cannot be counted clean either. Corpus totals: `gaps_open` 0×53 / >0×34 / absent×44; `sources_read` 0×73 / >0×14 / absent×44.
3. **Dashboard rule required**: `gaps_open: 0` must never render as clean/closed unless `sources_read > 0` AND `plan_ready: yes`; on current data that gate passes 0 files. Until then any "gaps closed / clean beats" stat derived from `gaps_open` alone is inflated by exactly these 53.

## Not done / limits
- Frontmatter only; body-text gaps (e.g. B061 `gaps[0..2]` in body, no frontmatter) not censused.
- No files modified in sz-jobs; fix (recompute gaps_open from body, backfill frontmatter on 38) is Ravi's call. Reviewer: ravi, pending-review; not self-reviewed.

STATS N-511 DOC ALL done-unreviewed claims=3 duplicates=0 gaps_closed=0 plan_ready=no json_writes=0 false_clean=53/131 gaps0=53 plan_ready_yes=0 reviewer=ravi effective=pending-review
