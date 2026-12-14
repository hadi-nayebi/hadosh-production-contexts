# ESC-CLAIM-BEFORE-DL-0235 producer report — row 34392
Producer: dispatcher worker 2026-12-14 02:39 EST (dl03:10, claimed 02:37).

## STATS
- claimed=1 done-unreviewed=1 gaps_closed=0 json_writes=0 plan_ready=no
- Files: plans/context/lane_queue.py, plans/context/strategy.py, plans/jobs/ctx/34392.md
- Tests: lane_queue.py --test exit 0 (OVERFLOW-DEADLINE PASS, OVERFLOW-DEADLINE-CLI PASS); lane_queue.py --test-review-claim exit 0; strategy.py --test exit 0 (REOWN-DEADLINE PASS)
- Consumer: `python3 plans/context/lane_queue.py overflow` exit 0; before fix 3 claimable, 0 of 5 due rows shown; after: 4 claimable + 5 named unclaimable deadline rows leading the listing

## CLAIMS
1. lane_queue.overflow() leads with every pending deadline row due <=30m/past regardless of id prefix/lane: dispatcher-claimable first, other-lane named UNCLAIMABLE-BY-DISPATCHER lane=<lane> (held/no-target/claimed_by/8484-8654 reasons appended), then ESC dispatcher, context PDF, dispatcher rows. Planted DASH-DUE-1 (fm stale-past, waiting_for dl+10m) + ESC-MAIN-DUE-1 (lane:main due+15m) lead ahead of PDF/FIX rows in both overflow() and the overflow CLI stdout (LANE_QUEUE_CTX env fixture); a row re-owned +120m does not lead.
2. Deadline = latest of fm deadline: vs waiting_for dl in both lane_queue.deadline_of and strategy.deadline_of; strategy.unclaimed_deadlines + esc_overdue use it. Planted: fm19:30/waiting23:20 at 22:40 not due; fm19:45/waiting22:50 due dl22:50 mins10; fm23:00 > waiting22:50 gives dl23:00.
3. consumer-check: python3 plans/context/lane_queue.py overflow → exit 0, head 02:39 EST: "# overflow (spare capacity): 4 claimable + 5 named unclaimable deadline rows (showing 9)" then 19273 AUDIO-U07-PAUSE [DEADLINE dl02:45 UNCLAIMABLE-BY-DISPATCHER lane=main], 30712 [dl02:50 lane=noema], 30752 [dl03:00 lane=noema], 30352 MAIN-OWED-2213 [dl03:00 lane=main], 33985 ESC-B099-INTEGRATE-0200 [dl03:00 lane=main], then AUDIO-BASE-100/34479/32924/STRATEGY-2226-R. Overflow head 02:39 EST = 19273 AUDIO-U07-PAUSE dl02:45 lane=main, 30712 dl02:50 lane=noema, 30752 dl03:00 lane=noema, 30352 MAIN-OWED-2213 dl03:00 lane=main, 33985 ESC-B099-INTEGRATE-0200 dl03:00 lane=main — all named unclaimable-by-dispatcher for their lane/main to claim or re-lane before dl. Fresh-LOG-window clause measurable only in later dispatcher runs.

consumer-check: python3 plans/context/lane_queue.py overflow
# overflow (spare capacity): 4 claimable + 5 named unclaimable deadline rows (showing 9)
   19273  T0  U07 AUDIO-U07-PAUSE  [DEADLINE dl02:45 UNCLAIMABLE-BY-DISPATCHER lane=main]
   30712  T1  U03 UPDF-VERIFY-U03-FRAMES-2-R  [DEADLINE dl02:50 UNCLAIMABLE-BY-DISPATCHER lane=noema]
   30752  T1  U03 UPDF-VERIFY-U03-FRAMES-3-R  [DEADLINE dl03:00 UNCLAIMABLE-BY-DISPATCHER lane=noema]
   30352  T?  U-- MAIN-OWED-2213  [DEADLINE dl03:00 UNCLAIMABLE-BY-DISPATCHER lane=main]
   33985  T?  U12 ESC-B099-INTEGRATE-0200  [DEADLINE dl03:00 UNCLAIMABLE-BY-DISPATCHER lane=main]
