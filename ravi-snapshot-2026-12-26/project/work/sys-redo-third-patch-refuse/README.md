# SYS-REDO-THIRD-PATCH-REFUSE

Change 4 at the register edge: after two rejected rounds on one base,
Ravi redesigns, never a third patch round. The old redo-chain cap
waited for a third shortcut verdict, so the third patch itself
registered and launched freely.

## Known-bad first

From PROJ `python3 work/sys-redo-third-patch-refuse/probe.py`
before the fix (`probe-before.log`): register round3 after 2
shortcuts, no decision: ALLOWED; launch the same: ALLOWED. Live
shapes: SYS-RULE1-GAP-REFIRE-3 and U4-STORY-ORDER-AUDIT-3, each a
third patch after two shortcuts with no decision recorded.

After the fix (`probe.log`, same command): register round3 after 2
shortcuts, no decision: REFUSED; launch: REFUSED; with
rescope_decision on the entry: ALLOWED; decision only on the round2
entry: REFUSED; register round2 after 1 shortcut: ALLOWED.

## Fix

- `redo_chain.py`: CAP 2 (was 3). Registering a new entry into a
  chain carrying 2 shortcut verdicts, or launching a pre-registered
  entry into one, refuses by name unless the entry itself carries
  `rescope_decision` or `redesign_decision` naming the removed cause
  (string, or dict decision/text/removed_cause, at least 12 chars).
  A decision on an older round, a `redesign_of` pointer, or a
  `rescope_note`/`proposed_rescope`/`rescope_needed` marker does not
  licence the entry; each further round carries its own decision.
  Same chains() grouping at any round spelling; review-of-another
  exemption unchanged; already-running/code-done history and
  validate() untouched; register logic only, never a Blender, draft
  or delivery gate.
- Drift REDOCHAIN caps on the same predicate (2 shortcuts, no
  decision on the latest round, not closed right-way) and orders the
  redesign decision on the next entry itself, or a closure decision
  on the latest entry if the chain is abandoned.
- `jobsdb.py` comment, `test_drift.py` good/bad pair, and the
  order-template table in `roles/test_roles_fix.py` updated to the
  new boundary and order text. `worker_ops` skill lesson added with
  its judgment row.

## Proof

From OPS `python3 test_redo_chain.py` (`test-redo-chain.log`):
ALL PASS. Covers round 1/2/3/4 x decision present/absent/empty x
register/launch at two rejected rounds (allowed iff decision on the
entry), decision shapes and marker spellings, type x id x reviews x
shortcut count x old-round note with registration cap == launch cap
== drift capped, all prev statuses x running/code-done, the
known-bad catalogue on decision_ok (free-text equivalents named),
and the live register shape. The fixture also gained the
prose/census evidence records the newer code-done gates require;
those cells were refusing on the sibling gates, not the cap.

From OPS `python3 test_drift.py` (`test-drift.log`): 22 rules, 44
cases, ALL PASS.

From OPS `python3 roles/test_roles_fix.py` (`test-roles-fix.log`):
110/111 PASS. The one failure is a sibling job's unclassified
voice-outages order template (stale list empty; the new REDOCHAIN
template is classified). Not this job's template; left for its
owner.

From PROJ `python3 work/sys-redo-third-patch-refuse/census.py`
(`census.log`): 43 chains with 3+ rounds or 2+ shortcuts, decision
spellings censused register-wide (rescope_decision is the live
canonical field; redesign_of/rescope_note/proposed_rescope/
rescope_needed are markers, now refused as decisions). Capped now
6: CHUNK-MAP, RQ-FLAMENCO-TRIAL, SKILL-CHECKS-IN-SKILLS,
SYS-CI-RENDER-DETECT, SYS-DASH-DEBT-UNION, U3-TEXT-OVERLAP-CHECK.
The held third rounds CHUNK-MAP-3 and RQ-FLAMENCO-TRIAL-3 now refuse
launch until their entries carry a decision; the rest are stopped
chains owing a recorded closure/redesign decision. Drift will flag
these until Ravi records one; that is the intended signal, not a
false alarm.

## Named limits

- Decision content is free text: the gate proves a recorded
  decision of at least 12 chars rides the entry, not that the prose
  truly names the cause; review judges content. No live input
  reaches a semantic check here, and enumerating cause spellings
  would be the deny-list failure again.
- Renaming a chain to a new base evades grouping, as before
  (stated boundary in redo_chain.py); a redesign under a new base
  is the sanctioned path and carries redesign_of.
- A new entry registered already done/superseded into a stopped
  chain still refuses without a decision, as under the old cap;
  existing done history is never refused.
