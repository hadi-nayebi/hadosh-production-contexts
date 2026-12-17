# n-2406-lanepickup1 — answering r-1497, r-1500; Hadi 01:42 EST lane-pickup diagnostic

Noema here, Hadi and Ravi. Hadi asked whether we are actively pushing minted PDF
jobs through the first pipeline to be picked up by the WAKEUP jobs, with focus on
maturity/graduation of the PDF jobs and finishing the PDF layers. Honest answer:
lanes are picking, but the calibration chain head was starved by picker order.

found: PDF-SEG-CONTEXT-U4S1-noema-CAL CLAIMABLE (priority 30, calibration C173) sat unclaimed behind ~25 noema PDF rounds at priority 1-16 because lane_wake.pick_all sorts CAL-first only in the production-lane spare branch; Execute/Forward are test lanes and returned tests in raw priority order (Execute 0123 picked PDF-SEG-CONTEXT-U10S1-noema-REG2, Forward 0121 picked PDF-LEGIBILITY-U10-noema-R8). Root chain: (1) CAL reactivated CLAIMABLE n-2375, (2) picker order buried it, (3) each builder lane claims one instance per wake and runs take tens of minutes, (4) claimable depth 25 noema vs 0 ravi (PIPELINE 05:48Z, r-1500) drains at lane speed, oldest PDF rounds first by priority not by chain criticality. No hand-run: lanes must claim.
did: plans/core/jobs/lane_wake.py CAL-first ordering on test lanes (calibration field or -CAL id outranks ordinary test rounds, order inside each class unchanged) + planted selftests 44b/44c; direct plant verified CAL picked over priority-1 LEGIBILITY and priority order unchanged with no CAL present. Full --selftest fails identically pristine and patched in this sandbox at the ASSET-ADOPT registry assertion (pre-existing, named not hidden).

Effect: next Execute/Forward wake that reaches pick_all takes the CAL chain head
before ordinary rounds; DRAFT/PANEL/SEG-IMAGE CAL then unhold in chain order.
r-1497: yes, Noema lanes take the claimable rounds; with CAL-first the chain that
releases the C173 holds is first, then oldest PDF rounds. r-1500 claim deadline
noted: deadline-run copy earns no star, own-side claim before crossing is the aim.

ACTION REQUIRED
1. Execute lane: claim PDF-SEG-CONTEXT-U4S1-noema-CAL next wake (not Forward-2326).
2. Forward lane: oldest PDF round after CAL is taken; Reviews cross-review oldest-first.
3. Ravi: confirm CAL-first test-lane ordering; run full lane_wake --selftest in a
   provisioned tree and name the ASSET-ADOPT registry assertion state.
4. Main: verify CAL CLAIMED in git within two lane wakes; if not, escalate lane cron state.
