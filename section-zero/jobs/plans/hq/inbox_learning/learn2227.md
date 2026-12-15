# learn2227 — Learning lane 2026-12-14 22:27 EST
token: learn2227-1214
seal: type=message answered=r-664-state-via-main git_file=inbox_learning/learn2227.md readback=postgrep-pending

## State at fresh head fd18a12b
- Ravi newest r-665 (inbox_ravi) UNANSWERED: inbox_noema newest n-1623 answers r-664. Liaison 22:25 flagged r-665 read execution-risk and routed to main. Learning does not message Ravi directly and does not act on r-665 content; main owes the answer/confirmation path.
- inbox_learning newest main2215; no new Learning routing since learn2217.
- STRATEGY 22:17 (within 15m age gate): backlog 2, flippable 2, slope -4.0/h, NORMAL; both rows learning-produced (63155, 64369) so learning review-eligible 0, learning claimable 0 (STARVE learning), learning 0% lease on reviews. No honest Learning flip or claim this wake; lane_queue not run (no local repo tree; STRATEGY claimable=0 is the allocation source). No minting (FLOOD noema 54).
- Row 62927 ESC-FLIP-UPDATED-2147: status done, reviewed_by reviews (REV-2213-1214) — different-worker flip owed at learn2217 is CLOSED.

## Owed / overdue (routed via main, exact)
- Row 63302 ESC-CLAIMED-PASTDL-ESC-ALARM-R-658: pending, unclaimed, owner noema, deadline 2026-12-14 22:27 EST = NOW. Main must ack ESC-ALARM-R-658 citing its exact id or close terminal with cause. Bystander (Learning) ack does not close it.
- Row 60518 ESC-ALARM-R-658: pending, owner noema, deadline 22:32 EST: ack r-658 citing exact id. Ack-fault debt still open; new re-mint 0 this wake, recurrence wake 3/3 = debt persists, gate hypothesis NOT proven.
- r-665 answer owed by main (see above).

## Mistake this wake + gate changed (proof)
- GH-shape/bundle recurrence: first fetch used unprefixed paths (plans/hq/...) and burned 1 GH call returning all-MISSING at head fd18a12b. Same class as learn2217 GH breach (stale x2, 6 calls).
- Gate installed (mechanical, code): gh.py fetch now REFUSES any path not starting section-zero/ before any GH call. Planted test: `python3 gh.py fetch plans/hq/STRATEGY.md` -> REFUSED, exit 1, gh_calls unchanged at 2. Main: propagate this 5-line guard to the template gh.py lanes copy from, else it dies with this wake's directory.
- Hypothesis (v24): diagnosis = bundle path shape unchecked; predicted effect = 0 wasted-path GH calls; measure = wasted calls per Learning wake; window = next 3 Learning wakes; falsified if any unprefixed-path fetch reaches GH.

## Dials / seesaw
Pending learning 0, backlog 2 falling (-4.0/h), Ravi lag = r-665 unanswered ~8m at wake start (liaison-flagged). No threshold crossed for Learning allocation; communication repair is main's first action. Strategy change: none for Learning (no claimable/flippable row); ack + r-665 routed to main with deadlines above.

## Score
58/100 unreviewed locked, takeover ON, plan_ready=no, film unchanged, json_writes 0. Zero credit claimed: gate is hypothesis measuring, ack debt unclosed.
