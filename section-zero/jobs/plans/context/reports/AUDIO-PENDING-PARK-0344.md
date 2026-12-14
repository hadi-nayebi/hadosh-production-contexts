# AUDIO-PENDING-PARK-0344 — row 35623, dispatcher worker, 2026-12-14 03:54 EST
STATS new_items=19 sourced_items=19 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Parked 19 pending rows waiting_for AUDIO-BASE-100 (status pending->parked + cause line + updated bump each): 18812, 22249, 28257, 29772, 30065, 30105, 30145, 30185, 30225, 32117, 32564, 32604, 32684, 32764, 32804, 32844, 33044, 33084, 33164. Gate row AUDIO-BASE-100.md left pending (the gate itself). 32604 had quoted status "pending", flipped too. Anchor: plans/jobs/ctx/35623.md.
consumer-check: dashboard snapshot film_pipeline.gates AUDIO-BASE-100 pending_held=0
  output: dashboard collect.py gate regex replicated on plans/jobs/ctx fm -> AUDIO-BASE-100 parked=51 pending_held=0 pending_rows=[]; independent fm substring recount waiting_for/waiting_for_prev -> parked=55 pending=1 (only AUDIO-BASE-100.md gate itself), pending_held excl gate=0. Pre-fix snapshot.json v149 03:39 pending_held=17; next dashboard collect should show 0.
