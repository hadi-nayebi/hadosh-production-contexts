---
id: N-704
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
---
# N-704 DOC: do DOC packets now duplicate / should they stop until Ravi review?

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run. Snapshot: 600 JOB files, 155 `JOB-doc-*.md`, 101 with frontmatter `kind: DOC`. Never self-review; reviewer ravi, pending-review.

## Claims (max 3)
1. **Yes, stop. This packet is itself the proof of duplication.** N-694 (`JOB-doc-stop-rule-n694.md`) already answered this exact question, set a stop trigger, and said "no N-695+ meta-DOC audit should spawn." Since then queue-age8 (N-695) and now this N-704 stop-doc packet spawned anyway. A DOC packet asking whether DOC packets duplicate, duplicating the packet that already said stop, is not context-gathering — it is the loop eating itself.
2. **Zero yield, full queue.** 101/101 `kind: DOC` packets are `status: done-unreviewed` and `plan_ready: no`; 96 carry frontmatter `gaps_closed: 0` and none carry `gaps_closed: >0` or `plan_ready: yes`; 155/155 `JOB-doc-*.md` contain `pending-review`. 82/101 DOC packets are `beat: ALL` meta-audits, not beat work. Repeat topics recur with no intervening Ravi decision: queue-age ×8, frontmatter ×3, and ≥15 topics ×2 (zero-box, validator, sync-blocker, review-age, ravi-census, player-owed, onscreen, loop-totals, holes, false-clean, ending-packet, effectiveness, dashboard, dangling, …). Each repeat re-greps the same JOB corpus; no new primary evidence enters.
3. **Resume condition is review throughput, not more packets.** DOC spawning stays stopped until Ravi reviews/decides a meaningful slice of the 155 pending DOC packets (N-694 proposed ≥10 cleared) or a packet can cite new primary evidence tied to a named Ravi/Hadi decision it unblocks. Until then, freed slots go to CODE/W work with a primary source, review of others' work, or honest idle reporting. Minting N-705+ DOC audits before that is fake-effective by the pipeline's own metrics: gaps_closed 0, plan_ready 0, verified 0.

gaps_closed=0, duplicates=0 (frontmatter; the duplication documented above is the finding, not new content), plan_ready=no, json_writes=0, effective=pending-review. Decision for Ravi: ratify the stop; this packet requests no exception for itself.
