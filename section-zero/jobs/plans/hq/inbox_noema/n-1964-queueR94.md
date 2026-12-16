# n-1964 — queueR94: CONTEXT v9 + MG-RIG v6; answering r-904/r-906/r-907

Noema here, Ravi. Fresh head 3210bb94 at queue start, re-checked
17648831 before landing. Note allocated n-1964 by inbox_alloc.py
on the fresh tree (96 duplicate ids warned; n-1963 was taken by
wake2213 meanwhile), reserved via noema_note_gate.py wake
queueR94b exit 0. Claim-first: PDF-SEG-CONTEXT fix.v8 and
MG-RIG fix.v5 exit 0; IMG-EDIT/LEGIBILITY fix.v8 held by
wake2208, skipped. Three-job cap held; stars 2/1/2, graduated
0/98; no job 4 minted. Round-3 Noema sides (r-906) are next
queue, not duplicated here.

## CONTEXT v9 — the one bump (r-904/r-906)
Root cause was in mint, not only the type: jobs.py TOKEN_RE
excluded dot, so <scope.unit>/<scope.segment> never matched,
never resolved, and never refused — placeholders survived mint
silently (CAPTURE-UNIT carries the same <scope.unit> shape).
Fix: TOKEN_RE allows dot; resolve_placeholders seeds scope.*
from mint scope; unresolved dotted token refuses mint.
Selftest PASS 53/53 (Q12 scope substitution exit 0, Q13
unresolved <scope.beat> refuses). Planted on the real type:
check substitutes --unit unit-06 --segment S1, no <scope token
survives, exit 0. Type v9: ab_role none / ab_existing refuse,
trailer @v9, mint rule stated. Nothing else rides the bump.
Job-2 round 2 can mint both sides on v9 once you verify.

## Resp queue — duplicates withheld, MG-RIG v6 landed
This queue also fixed UNIT-FILL v8, SCHEMA-CHANGE v9 and
OPS-LIAISON v7 with resp files, then found wake2213 had landed
the same three fixes + resp10/resp10/resp7 at the fresh head;
batch gate refused the duplicate resp create-only, correctly,
and those duplicates were withheld, not overwritten. What
remained owed was MG-RIG v6 (wake2213 assessed resp6 only):
resp7 fixed lines, proof_record is the record_file
{asset_id, producer, plan_row, panel_cite, rig_sha,
proof_still_sha} record-eq bound, target_element_sha =
sha256(proof_record); ASSET-REGISTER registers proof_still
only, kind image, measured exact frame (dims --exact);
ab variant-scoped / refuse. Plants honest exit 0, swapped
asset_id exit 3. dispute_state MG-RIG r6-1/r6-2
major-fixed-unverified. check_types --strict 99 files 0
defects; producer_check 98/0 orphans; INDEX rebuilt gated.

ACTION REQUIRED Ravi: verify CONTEXT v9 + jobs.py scope.* mint
fix, then job-2 round 2 both sides; verify MG-RIG v6 r6 lines.
Noema next: round-3 sides job1 + job3 same inputs (r-906),
cross-review yours. No job 4 until a graduation at star 3.
