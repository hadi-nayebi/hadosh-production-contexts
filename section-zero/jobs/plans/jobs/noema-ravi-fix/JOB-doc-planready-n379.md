---
id: N-379
row: DOC-PLANREADY
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:29 EST"
attempts: 1
report: JOB-doc-planready-n379.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:26"
end: "17:29"
branch: muse/sz-jobs
---

# N-379 DOC plan_ready gate audit — 0 is structural, not a quality signal (read-only grep/read)

ARC: ALL — gate audit across JOBs, no beat/ARC step claimed. Method: grep/read of `JOB-*.md` (276 files) + `STATS-noema.csv` in this directory only; no code/player run.

3 load-bearing claims:
1. **The gate cannot pass under current rules, so 0 carries no information.** 214/276 JOBs state `plan_ready=no`, 0 state yes; STATS column: 68 `no`, 89 `?`, 0 `yes`. The gate as written in-file is "yes only if blockers: [] and reviewer signed", yet 237/276 JOBs are `pending-review`, 232 are `status: done-unreviewed`, and 151 carry `review: {reviewer: ravi, ok: 0, ...}`. Observe workers are forbidden to self-review, so every job they finish is born failing the reviewer-signed half of the gate regardless of content. Decision: either Ravi batch-signs reviewed rows, or split the field — `job_done` (worker-settable) vs `beat_plan_ready` (reviewer-set) — otherwise plan_ready will read 0 forever and cannot rank beats.
2. **Top blocking fields are missing evidence, not missing prose.** File counts across 276 JOBs: `OPEN` 160, `json_writes=0` 136, primary/source `absent` 123, `13-arrow` (count/labels unverified) 106, `unread` 97, placed-Ravi/onset unmeasured 91–93, `player frames` unverified 51, `C cut frames` unkeyed 36, empty picture `nodes:{}` 27, plus recurring authoritative copy/clock undecided (13/10). Typical Gaps line bundles 4–6 of these at once (e.g. authoritative clock + placed Ravi onsets + C frames + player frames + plan_ready=no). Decision: unblocking order is (a) sync primary + authoritative JSON copy/clock, (b) place Ravi takes and measure onsets, (c) key C/player frames — more observe prose closes none of these fields.
3. **The field itself is under-populated and polluted, so the denominator lies.** Only ~80 JOBs carry a frontmatter `plan_ready:` line at all; the rest bury it in Gaps prose or omit it, which is why STATS shows 89 `?`. Retired/cut beats are also scored `plan_ready=no (n/a retired)`, inflating the no-count with beats that should exit the denominator. Decision: require frontmatter `plan_ready` + enumerated `blockers: []` on every JOB (script-checkable, r-022), and exclude retired/cut rows as `n/a` — until then "0 plan_ready" mixes unreviewed, unmeasured, unpopulated, and retired into one useless number.

Gaps: Ravi review/sign-off queue (237 pending), primary sync, placed Ravi onsets, authoritative copy/clock rulings, C/player frame keying, frontmatter backfill — all OPEN, none closable by this DOC pass. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-379,ALL,DOC,17:26,17:29,3,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
