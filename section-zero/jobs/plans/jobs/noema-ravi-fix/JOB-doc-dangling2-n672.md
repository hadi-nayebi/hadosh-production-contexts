---
id: N-672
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
updated: "2026-12-11 18:18 EST"
branch: muse/sz-jobs
---
# N-672 DOC audit: dangling taxonomy packet (adoption + decision rules)

Read-only grep of `JOB*.md` in ravi-fix/ only (573 files at snapshot); no project code run. ARC-tag: cross-cutting referential integrity. Dedup vs N-664 (census + 3 classes named): this packet audits adoption since N-664 and adds the exclusion rule + decision tree N-664 lacked; no census claim repeated as new. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Taxonomy proposed, adoption = 0 registry rows.** `class: dangling|orphan|phantom` occurs exactly 1× in 573 files — inside N-664 itself; `disposition` appears in 6 files, none a dangling registry. Union dangling|orphan|phantom|nonexistent|unresolved now spans 81 files (dangling 4/16 hits, orphan 7/14, phantom 16/27, nonexistent 11/14 — inflated by meta-audits like this one). Until a registry file exists with rows, every new audit re-counts prose instead of closing instances; packet must be a file Ravi owns, not another JOB doc.
2. **`unresolved` must be excluded from the dangling packet — it is mostly not referential.** 50 files/52 hits, but sampled hits are unresolved ARC boundary, sign convention, voice identity, chip count, draft direction — decision-state, not missing targets. Including it (as N-664's union partly did) swamps the 1 concrete dangling ref (B035 `speedboat-ring-pulse`, N-664) under ~50 decision items and guarantees the packet never empties. Split: `unresolved-ref` (target named, not found) enters packet; `unresolved-decision` stays in beat gaps. Same caution: `phantom` B069/B070 hits are intentional-id records, not defects to queue.
3. **Packet decision tree + default disposition (for Ravi adoption, not worker-applied).** Classify in order: (a) target exists but unreferenced → `orphan`, disposition `ruling-needed`, never auto-wire; (b) id intentionally zero-length/placeholder → `phantom`, disposition `preserve`, excluded from cleanup queues; (c) reference names nonexistent target → `dangling`, disposition `fix-or-remove` by owner of referencing beat; (d) cannot tell from primary → `unclassified`, disposition `preserve+flag` (default for all rows until classified — deletion/wiring is never the default). Required row fields: `ref, source_file:line, class, disposition, owner, reviewer, base_checked`. Acceptance before any cleanup job: Ravi adopts schema + 1 seeded row per class (B035 pulse=dangling, five/098.wav=orphan, B069/B070=phantom) verified against primary. plan_ready=no until then.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-672,ALL,DOC,18:17,18:18,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
