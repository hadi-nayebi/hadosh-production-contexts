---
id: N-444
row: CTX-CODE-B005
beat: B005
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:38 EST"
attempts: 1
report: JOB-ctx-code-b005-n444.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:38"
end: "17:40"
branch: muse/sz-jobs
---

# N-444 CODE B005 observe — SKIP (primary CODE/JSON unreachable in sz-jobs)

ARC: opening dimension-ladder / pencil-route fork — B005 teaches C001-005-7, relies on -6, sets up B006 next move and B012 first trouble stop (`sz-jobs/section-zero/jobs/plans/context/B005.md` CONCEPTS); 13-arrow rule in force, no new arrow claim made here.

Preflight (text only, no code run): row 2120 B005 CODE pending names scripts `opening/axes/labels.py, opening/mix.py, opening/pages/render.py, opening/screen/render.py` (`sz-jobs/section-zero/jobs/plans/CTX_JOBLIST.md:2114`). None reachable under `~/workspace/section-zero/sz-jobs` (no `opening/*.py`, no `b001-005.json` found). SKIP — no CODE-vs-intended verdict faked from secondary reports.

3 load-bearing claims, 0 duplicates (none restates B005.md's single CONCEPTS line):
1. **CODE primary absent, so intended-vs-JSON is unverifiable here.** The four named opening scripts and the `b001-005.json` cited by `reports/CPT-B001-B005.md` (claims 3-5: crt-text LLM B001-B006, arrow asset, B005 pencil-route fork) are not present in sz-jobs; that report is secondary, not a substitute for reading the code/JSON. Decision: sync opening/ + scene JSON into sz-jobs (or point row 2120 at their real path) before any CODE observe; until then gaps_closed=0, plan_ready=no.
2. **B005 context is concepts-only despite gaps_open:0.** `B005.md` frontmatter: `sources_read: 0, passes_done: 1, plan_ready: no — missing: everything except concepts`; `COMPLETENESS.json` B005: `score 9.1, checked 0, plan_ready false`, only `concepts:true` of 11 met fields (clock/cut/frames/live/chatgpt/hadi/style/audio/assets/handoff all false). `gaps_open:0` in both therefore means "no gaps recorded", not "complete" — do not read it as readiness.
3. **COMPLETENESS B005 is internally inconsistent on live/built.** Same entry has `met.live:false` yet top-level `"live": true, "built": true`. Which field a dashboard trusts changes B005's status; Ravi to rule which is authoritative before stats count B005 as live/built.

Gaps: primary sync (claim 1) + live/built ruling (claim 3); reviewer ravi, never self-review.

STATS: `N-444,B005,CODE,17:38,17:40,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
