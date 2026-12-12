---
id: N-411
row: DOC-LIVE-CLOCK
beat: B082-B109
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:35 EST"
attempts: 1
report: JOB-doc-live-clock-n411.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:32"
end: "17:35"
branch: muse/sz-jobs
---

# N-411 DOC live-root clock evidence search, B082/B083/B109 (read-only grep/read, no code run)

ARC: cross-beat. Tests N-399 claim-1 gate step (i) — read live root B082 end / B083 start / B109 end + total runtime — against docs only (ravi-fix JOB*.md + hidden_files grep for the candidate absolute times). Result: gate CANNOT pass from docs; no live-root time for any of the three beats exists in any doc searched. Never self-reviewed.

3 load-bearing claims, 0 duplicates vs N-377/N-384/N-390/N-399 (they list the gap; this searches and bounds it):
1. **Zero live-root times for B082/B083/B109 in docs — every number on record is a staged copy.** B082 560.244–567.945 (N-342, sz-jobs b078-082.json; plan clock 532.678–539.045, +27.566s). B083 J0118 589.345–595.705 vs frag_new 582.798–589.158 vs final_script start 594.26 (N-343). B109 J0118 822.778–836.258 vs frag_new 816.231–829.711 vs J0107 timeline 812.288 (N-369). Grep of hidden_files/*.md for 822.778/816.231/589.345/582.798/560.244 outside ravi-fix JOB-ctx/JOB-doc docs: no hits — no doc quotes any of these as live-root values, and no doc gives a different live value either. Decision: N-399 gate (i) requires an actual live-root read (root + b078-082/b083-086a/b102-107 fragments at live head), not another doc pass; until then clock authority stays undecided and no +6.547s rebase is signed.
2. **The only live-root clock evidence in docs stops at 254.171s — before all three beats.** JOB-live-3f47149-audit.md: live `muse/section-zero-polish@3f47149` root `duration=254.171`, `integration.playUntil=254.171` (4:14.171), scope B011–B031. That head predates B082 (~560s staged) entirely, so it cannot discriminate J0118 vs frag_new clock, and citing it as "live clock checked" would be a false pass. Decision: any live-clock evidence tuple (per N-405 schema) must name live head SHA + fragment path + beat start/end read from that head; 3f47149/254.171 fails that test for B082+.
3. **Liveness itself is contradictory at B083 and negative at B109, so "live neighbours" may not exist to anchor to.** N-343 claim 1: JOBS.md J0187/J0227/J0233 say B083–B086a build live (f346cc4, v84) while B083.md STABLE says "Not in the live video"; both sz-jobs copies are picture-empty skeletons, so neither proves live content. N-369: B109.md STABLE "not in live video", P096 docs claim no b108-109 fragment exists. If B109 is not live, gate step (i)'s "B109 end + total runtime" has no live value and total runtime must come from the last live beat, whichever that is. Decision: live-root read must first enumerate which beats/fragments live root actually includes (include list + playUntil), then read B082 end/B083 start if present; absent beats are recorded absent, not inferred from staged copies.

Gaps: live head SHA + root include list/playUntil, live B082 end/B083 start (if present), last-live-beat end/total runtime, frag_new-vs-J0118 content diff, field-level shift list, Ravi signature, plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-411,B082-B109,DOC,17:32,17:35,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
