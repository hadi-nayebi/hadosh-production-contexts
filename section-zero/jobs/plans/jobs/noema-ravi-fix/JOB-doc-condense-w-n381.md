---
id: N-381
row: DOC-CONDENSE-W
beat: ALL
family: DOC
stage: condense
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:31 EST"
attempts: 1
report: JOB-doc-condense-w-n381.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:28"
end: "17:31"
branch: muse/sz-jobs
plan_ready: no
---

# N-381 DOC condense — playbook checks from W-lane lessons (read-only grep/read, no code run)

ARC: ALL — W-lane method for every ARC step; no beat/picture claimed, 13-arrow n/a.
Sources: 111 `ravi-fix/JOB-ctx-w-*.md` (grep counts below), JOB-doc-planready-n379.md, JOB-doc-hq-reconcile-n380.md.

3 load-bearing claims (playbook checks), 0 duplicates:
1. **CHECK preflight-before-claims: primary reachable AND correctly routed, else SKIP/BLOCKED with 0 claims.** 40/111 W JOBs carry Preflight, 31 BLOCKED/SKIP, 16 done-partial, 18 "not faked", 9+ "absent on Noema machine". Routing traps recur: oned/ ends B020 (not B021+/B056 primary), glaze/ is plate-only for some beats, radial/five/comment/overlay packages absent — reading the wrong package is as fake as reading none. Playbook: worker first ls/grep-verifies the exact primary path for its beat (incl. numbering offset, 10/111 flag numbering, 1 phantom beat); FAIL = status blocked/skip, 0 claims, named missing path — never substitute secondary brief/final_script prose and call it observe.
2. **CHECK effectiveness: ≤3 load-bearing claims, 0 duplicates, each primary-cited, and gaps_closed≥1 or decision-changed.** 64/111 state "3 load-bearing", 87 mention duplicates, yet most gaps_closed=0 and plan_ready=no — sourced restatement, not progress (cf. B049-B057 audit: 61 claims, 34 duplicates, effective 0/9 in memory). Playbook: dedup against prior JOB for same beat before writing; a claim counts only with primary file:line/measured value not already in the ledger; if no gap closes and no decision changes, mark effective=no honestly instead of inflating sourced_items.
3. **CHECK review/gate separation: reviewer≠owner always, and plan_ready is reviewer-set, not worker-claimed.** 111/111 W JOBs name reviewer ravi; N-379 shows plan_ready 0/276 is structural (237 pending-review, gate needs reviewer sign-off workers cannot self-give). Playbook: worker ends done-unreviewed/pending-review with enumerated blockers[] + frontmatter plan_ready (r-022); only Ravi flips verified_ok/effective/plan_ready. Any self-review, conditional pass, or plan_ready=yes without Ravi sign-off = automatic defect, however good the claims.

Gaps: Ravi review pending (verified_ok=0, wrong=0); checks not yet enforced by script/dashboard; primary sync + numbering map still OPEN. Never self-reviewed; reviewer ravi pending-review.

STATS
job,beat,pass,start,end,minutes,new_items,sourced_items,verified_ok,verified_wrong,duplicates,playbook_defects,effective,reviewer,json_writes,events_added,gaps_closed,plan_ready,authority_read
N-381,ALL,DOC,17:28,17:31,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y
