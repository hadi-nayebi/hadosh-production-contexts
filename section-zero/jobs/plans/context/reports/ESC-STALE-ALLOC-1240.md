# ESC-STALE-ALLOC-1240 row 50047
maturity: raw
## STATS
target: plans/context/strategy.py (STALE_ALLOC_RULE, _stamp_entry, annotate_stale_allocations)
test: python3 plans/context/strategy.py --test -> STALE-ALLOC-1240 PASS, STRATEGY-TEST PASS, exit 0
consumer-check: python3 plans/context/strategy.py exit 0 -> review NORMAL backlog 5/5 flippable, dispatcher review slots 0/4; STRATEGY.json generated_at 2026-12-14 12:58 EST oldest10 5/5 stamped esc_unclaimed 1/1 stamped allocation_asks 6 stamped; NUMBERS.json generated_at 12:58 EST oldest10 stamped; STRATEGY.md:19-29 stamp on actions + oldest10 lines
planted: snapshot 12:40 row 6450 done-unreviewed@10:00 flipped to done/effective-yes@12:45 -> flipped_since=True landed_since=True, exclude_flipped keeps [6451]; ESC 3593 pending->claimed flipped True landed False
## CLAIMS
Every oldest10 and ESC-UNCLAIMED/ESC-FROZEN-PROOF entry carries generated_at + flipped_since=False + landed_since=False + state_at_generation="<status>@<updated>" read at generation (ESC entries now also status/updated/claimed_by). decide() emits allocation_asks beside actions with the same stamp plus backlog/esc/oldest10 state; STRATEGY.json/NUMBERS.json carry generated_at + stale_alloc_rule; STRATEGY.md quotes the rule and stamps actions header/bullets and oldest10 lines. annotate_stale_allocations(entries, fresh_rows, exclude_flipped=False) re-checks a snapshot: flipped_since on fresh status/updated differing from state_at_generation or row missing, landed_since on fresh status done or effective/verdict/settled present, stale_reason names both states. No GitHub calls, no staging, live branch untouched. token stalealloc1240-1214
