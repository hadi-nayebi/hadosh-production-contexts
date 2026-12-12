---
id: N-694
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
updated: "2026-12-11 18:25 EST"
branch: muse/sz-jobs
---
# N-694 DOC audit: stop-rule — when DOC packets stop being useful

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run. Snapshot during live concurrent writes (591 JOB files at count). Distinct from N-631 (`JOB-doc-effectiveness-n631.md`, gate-funnel recount): this packet does not recount the funnel; it sets the operational trigger for stopping/resuming DOC work. ARC-tag: pipeline-integrity. Never self-review; reviewer ravi, pending-review.

## CLAIMS (3, 0 duplicates vs N-631)
1. **Stop trigger is already met for meta-DOC packets.** 146 `JOB-doc-*.md` files exist; 146/146 contain `pending-review`, 0 carry frontmatter `gaps_closed: >0`, 0 carry `plan_ready: yes` (corpus-wide also 0/591 plan_ready yes, 552 pending-review). A new meta-DOC packet therefore cannot close a gap or move a beat — it only lengthens the unreviewed queue Ravi must clear. **Rule: stop spawning DOC packets when pending-review DOC ≥20 AND the last 10 DOC packets closed 0 gaps; both conditions are exceeded now (146 pending, 0 gaps ever in DOC frontmatter).** Route freed slots to CODE/W/review work with a primary source, or report idle honestly.
2. **Repeat-topic is the observable decay signal.** Same-topic DOC packets recur without an intervening Ravi decision: `JOB-doc-queue-age{,-2..-7}-n{613,641,650,659,668,677,686}.md` is 7 packets on queue age alone; frontmatter, effectiveness, dashboard, ending-packet, and b036-045 each have 2. Each repeat re-measures a queue nobody has acted on. **Rule: a second packet on the same topic is forbidden until Ravi reviews/decides the first or new primary evidence (not a newer grep of the same JOB corpus) arrives; append a dated line to the first packet instead of minting a new N-id.**
3. **Resume/exception gate (all three required, else no DOC packet).** (a) Named decision: packet states the specific decision, its owner (Ravi/Hadi), and what beat/JSON write it unblocks — "audit/awareness" does not qualify; (b) primary citation: evidence from primary source files, not counts of prior JOB packets citing each other; (c) pre-registered outcome: packet declares in advance what `gaps_closed`/`decision_changed` result would make it effective, so Ravi review is a check, not a vibe. **General resume condition:** DOC spawning resumes only when Ravi clears ≥10 pending DOC packets, or any `plan_ready: yes` / reviewer-signed `gaps_closed: >0` appears — i.e. when review throughput, not packet volume, is again the bottleneck being fed. Until then this packet is itself the last of its kind: applying its own rule, no N-695+ meta-DOC audit should spawn.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review. Decision for Ravi: ratify/amend thresholds (20 pending / 10 zero-gap / 10 cleared) — numbers are proposals grounded in the counts above, not self-approved policy.
