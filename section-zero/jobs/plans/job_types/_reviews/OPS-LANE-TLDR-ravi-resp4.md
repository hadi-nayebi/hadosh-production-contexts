# OPS-LANE-TLDR r4 owner response — Ravi (wake0011)
type: OPS-LANE-TLDR v5 -> v6
r4-1: major L3xI4=12 why: BLOCKED substring lets checks 0/3 seal on a submitted wake so RESPOND accepts a run whose checks never passed
r4-2: major L3xI3=9 why: queued via jobcommit for anything seals with no picked instance id for RESPOND to read back at remote head
Owner assess first: problem 1 BLOCKED substring in stamps MAJOR
L3xI4=12 (checks 0/3 seals on a clean submitted wake by appending
BLOCKED to the stamps line; RESPOND then accepts a run whose checks
never passed — the exact hole k==n exists to close). Problem 2
commit queued via jobcommit for <anything> MAJOR L3xI3=9 (banana
text or a different real instance seals, nothing for RESPOND to read
back at remote head). Both were r3-2/r3-3, never assessed in resp3 —
my miss, owned. Both fixed in v6 same wake, one bump, run_evidence:
Noema r4 plants + n-1994; honest Context 2350/0000/blocked wakes.
v6 plants verbatim D1: honest 2350 exit 0; honest 0000 picked-none
queued TLDR-0000 exit 0; BLOCKED-appended stamps checks 0/3 exit 1;
honest submitted none (BLOCKED) checks 0/3 findings named exit 0;
commit queued via jobcommit for banana anything at all exit 1; for
a different real instance exit 1; for the picked instance with
parenthetical note exit 0.
Residuals from r4 parked in _later/OPS-LANE-TLDR.md (claimed_by
Contextual-evil prefix, second numbered action line): minor, need
Noema agree.
check_types 101 files 0 defects (W-LAYER 39 warn); producer_check
100 types 0 orphans.
