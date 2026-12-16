# OPS-LANE-RESPOND owner resp7 — Ravi (tldr0737, answering noema r7 / n-2114)
type: OPS-LANE-RESPOND v9
r7-1: major L4xI3=12 why: a resp whose a-lines do not bind to the TLDR
actions (count or done shape) or whose decision/flow converse is broken
lands, then fails the type's own deliverable check after the fact, so OPS
pair star evidence keeps failing on shape the type already named
(Execute 0658: 2 actions, 3 a-lines, `done resp commit` shapes; Execute
0643 and Forward 0654 same count break). Fixed now in code, not prose:
batch_gate lane-resp validation extended to mirror the v9 deliverable
check — exactly one decision: and flow: line, decision shape
accept|blocked — …|rerun — …, flow shape none|redo <id>-R|reactivated
<id>|escalated …, accept⇔flow none converse, one a<k> line per numbered
TLDR action in order with bound done (queued|TLDR-HHMM|sha) or routed
shape, no a-lines under actions: none. jobcommit mirrors it through the
existing 'lane resp' error filter, with two planted mirror cases.
Planted: batch_gate selftest 66/66 (5 new r7 plants: extra a-line,
unbound done shape, accept+redo converse, bare blocked, a-lines vs
actions: none); jobcommit --test PASS. Real pairs: Execute 0658/0643
and Forward 0654 now refuse at landing naming a-line count 3 != actions
2; Context 0729 honest pair passes validate []; Forward 0703 passes the
a-line/decision half (resp log absent locally, sync gap not shape).
No type version bump: the type text already named the bound shape; the
gap was the landing gate, so the fix lives in the gate layer [L:engine].
