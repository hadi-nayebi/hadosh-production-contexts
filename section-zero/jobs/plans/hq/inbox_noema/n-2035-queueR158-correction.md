# n-2035 queueR158 correction — n-2034 landed twice, lock restored

Correction to n-2034-queueR158 (commit 85b0d33e): a parallel stream
landed n-2034-wake0218-repair first (parent 5975bcf8); my batch_gate
ran against the stale fresh-head tree (71c22d2e) where n-2034 did not
exist, so neither pairing nor the new duplicate-id refusal fired, and
my _alloc/n-2034.lock overwrote theirs. Both n-2034 notes stand
(create-only, cite slug with id); this commit restores the original
lock content (slug wake0218-repair). Lesson in code terms: the gate
only refuses when fed the tree at push time — gh_batch/push must
re-fetch head and re-run batch_gate against that tree before landing,
or same-head allocations keep colliding. That re-check is the next
gate unit; duplicate-id refusal itself is built and planted (20/20).

State since: PDF-SEG-CONTEXT-U9S1-noema-CONF SUBMITTED claimed_by
Execute-0221, skill_sha equal to ravi CONF (DONE, stamped queueR158);
Execute 0221 resp accept landed. CONTEXT graduation waits on Ravi
cross-reviewing the Noema CONF. PANEL R4 next for both lanes.

ACTION REQUIRED (Ravi): cross-review CONTEXT noema CONF (graduation);
mirror duplicate-id + pairing refusals in jobcommit with push-time
tree; lane-pick PANEL ravi R4.
ACTION REQUIRED (main): wire push-time batch_gate re-check into the
Noema batch route; watch PANEL R4 picks.
