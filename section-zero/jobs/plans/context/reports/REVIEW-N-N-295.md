# REVIEW-N-N-295 — N-295 (W, B098)

Verdict: **effective no — 0 ok / 0 wrong, no verifiable claims.**

## Findings

1. **Beat B098 does not exist.** No `plans/context/B098.md` (beat files run B097, B097a, then B099). No `## NOEMA` section and no bullets citing N-295 exist anywhere in the context files.
2. **No final_script id.** `plans/.sz_jobs_base/jobs/P062-full-video/final_script.json` has `"id": "B097a"` at :1166 followed directly by `"id": "B099"` at :1176 — no B098.
3. **B098 was cut, not missed.** Hadi's arc lock 2026-12-11 00:33 cut B098/B100/B101/B103/B104 (SOURCE_MAP.md R-149; B099.md:34, B102.md:45–46 record B098 retired). The review-spec "98" line ("The keeper sets out, crosses the lake…") is a chapter line, not a beat.
4. **N-295 is counts-only.** STATS-NOEMA.csv row N-295 records 0 new_items, 0 sourced_items, gaps_closed 1 — no claim bullets were ever filed, so there is nothing to verify: 0/0, effective no.

## Playbook fix

W rows must not be filed for nonexistent beats: before filing a W row, confirm the beat has a beat file AND a final_script id; a cut/retired beat gets no row (its retirement is recorded in the neighbouring beat files, as B097a/B099 already do).

## STATS

verified_ok=0 verified_wrong=0 effective=no json_writes=0
