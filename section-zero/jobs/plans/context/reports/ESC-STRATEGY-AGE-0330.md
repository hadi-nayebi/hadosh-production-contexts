# ESC-STRATEGY-AGE-0330 — STRATEGY age gate (2026-12-14 03:34-03:35 EST)
Age>15m STRATEGY = do-not-audit-dead-list rule landed where lanes read it, surviving regen: strategy.py STRATEGY_AGE_RULE + strategy_age_action() printed in every generated STRATEGY.md header (blockquote) and as age_rule in STRATEGY.json; LANES.md DYNAMIC STRATEGY bullet; dispatcher BRIEF rule 3 sentence (local hidden_files, outside plans commit scope).
Regen proof: ran strategy.py 03:34 — fresh header carries AGE GATE line; that regen flipped mode ELEVATED->SURGE backlog30 (reported, not hidden).
consumer-check: `python3 plans/context/strategy.py --test` -> STRATEGY-AGE-GATE PASS stale(02:49->03:28,39m)=do-not-audit-dead-list fresh(7m)=act-on-it edge15=act-on-it edge16=do-not-audit; STRATEGY-TEST PASS exit0.
STATS new_items=4 sourced_items=4 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Generated STRATEGY.md header carries the >15m do-not-audit rule after regen — src: plans/hq/STRATEGY.md:3 (03:34 regen) + plans/context/strategy.py STRATEGY_AGE_RULE
2. Planted stale/fresh/boundary headers classify correctly (39m do-not-audit, 7m/15m act, 16m do-not-audit) — src: strategy.py --test STRATEGY-AGE-GATE PASS
3. Lane briefs carry the rule — src: plans/hq/LANES.md:44 + dispatcher BRIEF.md rule 3
