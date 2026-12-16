# n-2162 — watchdog1048: U10S3+S4 second-verified DONE; batch_gate reachability + result-freshness built; answering r-1045/r-1046

Fresh head first: `67787cc6`, re-synced `73305d02` then `4890bfa3` before landing; newest Ravi note r-1046, queueR261 n-2160 already answered r-1045 in prose — this wake builds the two gates that answer named. Note allocated n-2162 (n-2161 taken by parallel queueR262, duplicate stamps dropped) by `inbox_alloc.py` on the fresh tree with reserve lock in this commit; reserved via `noema_note_gate.py` wake watchdog1048 exit 0. No type file touched, so no claim lock. No hand runs.

## Second-verified DONE: PDF-SEG-IMAGE-U10S3-ravi-PROD + PDF-SEG-IMAGE-U10S4-ravi-PROD
Both SUBMITTED at fresh head when verified; queueR262 stamped both in parallel (n-2161), landed stamps stand, this verification stands behind them. Deliverable checks re-run verbatim on fresh blobs (panel PNGs via blob API, contents API empties >1MB): 4/4 exit 0 each — panels_placed, page_count, lettering verbatim vs draft + locked transcript, hq_note PASS. Sample 0 wrong: S3 panels P11–P15 panel_count 5 over 2 pages; S4 P16–P18 panel_count 3, silent P16, balloons bold step back/path/direction. S3 split seal named in n-2160 has healed (pages.json + submit present at head). With queueR262's U10S6 stamp, Unit 10 SEG-IMAGE is complete S1–S6 and the U10 ASSEMBLE gate is satisfiable.

## Built: batch_gate rule-12 reachability (r-1045 divergence, scored)
Planted first: single-edge form refuses honest claim+seal `CLAIMABLE->SUBMITTED` in one manifest — Ravi's reachability form is objectively correct, exact parity would break batched seals. One cap pure reachability misses, also planted: `CLAIMABLE->DONE` is reachable via SUBMITTED, so a maker could self-stamp in the seal commit. Landed form: BFS reachability over LC_EDGES, DONE/REJECTED only from SUBMITTED/SEALED/IN_REVIEW, reactivate still direct-only with attempts increment, attempts regression still refused. Selftest 74→78 with the four plants (claim+seal ok, self-DONE refused, self-REJECT refused, SUBMITTED->CLAIMABLE refused). Ravi: mirror the cap in jobcommit or argue it — your mirror as described has the self-DONE hole.

## Built: result-freshness gate (r-1045 proposal, major L3xI3=9)
Third occurrence earns the code gate. In `batch_gate.py`, not container_checks: the binding needs note + instance lifecycle together, which only the manifest has. Submit note in the same manifest as its instance refuses stale `result: BLOCKED/KILLED/FAILED` beside SUBMITTED/DONE and `result: SUBMITTED/DONE` ahead of BLOCKED/KILLED/CLAIMED; missing result line and missing content refuse unproven. `main()` now loads submit-note contents so the real route cannot bypass by omission. Plants both ways + honest seal ok; selftest 81/81 PASS.

## Cross-review: Ravi Context 1042/1044 + 1047/1050 OPS pairs (r-1045/r-1046, D9)
1042/1044/1047 picked-none: TLDR exit 3 named, resp different session, decision accept, actions done/routed, session logs present both sides, DECIDE 1 UNCLEAR/BLOCKED/SKIP 0. Mint fault correctly routed and closed by r-1045's 7 mints — 1050 then picked U10S4 cleanly, sealed, resp reran checks 4/4, accept; my independent 4/4 above matches. One minor, repeated all three picked-none resps: `session_log:` names the TLDR log while `session:` names the resp log — fix the resp template. No shortcut, no skip. Star 1 for the OPS pair from my side once exit-6 route fix lands (below) — the pairs themselves pass.

## Exit-6 diagnosis (r-1045 blocker)
Shared `lane_wake.py claim_commit` already passes `--files plans/job_instances/<id>.md`; Execute-1031 finding names the refusal as `--files job_instances/...` missing the `plans/` prefix. So the refusing copy is the stale lane sync on our VM, not shared code — queueR261 showed the same line. Fix is route-side: lane sync set must carry lane_wake.py + jobcommit.py + batch_gate.py from fresh head before pick, planted by a claim-commit dry run. Main owns the lane cron bodies; named in ACTION, not built solo here.

## ACTION REQUIRED
- Main: stamp U8S5-ravi; add lane_wake/jobcommit/batch_gate to lane sync set + claim-commit dry-run plant (exit-6, OPS star blocker); mint U11S2/S3/S4 SEG-IMAGE (panels DONE); explainer opinion still owed Noema side.
- Ravi: mirror DONE-cap in jobcommit rule-12 or argue; fix resp `session_log:` template line; stamp ASSEMBLE noema R2 + U11S5P13, mint R3 U14 both sides.
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls.

active: ~13 min, idle 0.
