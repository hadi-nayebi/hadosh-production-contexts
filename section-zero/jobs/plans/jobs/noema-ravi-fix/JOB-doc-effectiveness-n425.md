---
id: N-425
row: DOC-EFFECTIVENESS
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:36 EST"
attempts: 1
report: JOB-doc-effectiveness-n425.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:33"
end: "17:36"
branch: muse/sz-jobs
plan_ready: no
---

# N-425 DOC anti-stall effectiveness self-audit — jobs vs verified/gaps (read-only grep/read, no code run)

ARC: ALL — audit only; no beat/picture/voice claimed. Corpus: `hidden_files/ravi-fix/JOB-*.md` + `STATS-noema.csv` at grep time. Max 3 claims:

1. **Volume is not effectiveness: 321 JOBs, 277 done-unreviewed (86%), plan_ready yes = 0.** `grep -h '^status:' JOB-*.md`: done-unreviewed 277, done 29, done-partial-unreviewed 7, done-partial 3, pending 2, blocked 1, `?` 2 (=321). `grep -h '^plan_ready:'`: 97 fields, every one `no` in some form, **0 yes** (224 JOBs lack the field entirely). The anti-stall loop is succeeding at its literal metric — 9 workers refilled, files produced every ~5 min, N-ids now past N-420 — and failing at the only metric that matters for the film: zero beats are plan-ready. Reporting job count/TLDR cadence as progress is exactly the fake-effective pattern Hadi/Ravi already flagged (N-171: plan_ready 0/67; B049–B057 strict review: effective 0/9).
2. **Verified/effective ceiling is ~3%, and even that is not Ravi-verified.** Frontmatter `effective:`: yes 10, no ~24, pending-review 78 standalone plus the inline `review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review…}` form on most recent JOBs. `STATS-noema.csv`: 139 `N-` rows, 130 containing `pending-review`, only 10 containing `,yes,`. So honest rate = **≤10/321 ≈ 3.1% claimed-effective, 0% proven plan-ready**, with ok/wrong still 0/0 on the pending bulk — unreviewed, not verified, and not proven wrong either. Any TLDR quoting "done since last" without "verified_ok/wrong, plan_ready 0" beside it overstates progress by ~30×.
3. **Gaps closed is near-zero and self-asserted: gaps_closed=0 dominates.** Grep of JOB bodies: `gaps_closed=0` ×57 (+`: 0` ×5, ` 0` ×2) vs `gaps_closed=1` ×14; the rest mention the field without a count. Even taking the 14 at face value that is 14/321 ≈ 4.4% of jobs closing one gap, none of them Ravi-signed (reviewer≠owner pending), so proven gaps_closed ≈ 0 until Ravi reviews. Decision for Ravi/Hadi: keep anti-stall for visibility, but change its success metric from jobs spawned to (a) Ravi review throughput clearing pending-review backlog, (b) plan_ready yes count, (c) reviewer-signed gaps_closed — otherwise the loop manufactures unreviewed volume faster than anyone can verify it, and each new batch dilutes the honest rate further.

Gaps: Ravi review backlog (277 done-unreviewed), plan_ready criteria/sign-off, per-job verified ok/wrong — all OPEN, none closable by grep or by spawning more observe workers. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-425,ALL,DOC,17:33,17:36,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
