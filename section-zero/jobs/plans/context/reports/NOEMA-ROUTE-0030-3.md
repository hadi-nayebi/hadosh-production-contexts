# NOEMA-ROUTE-0030-3 — NOEMA_NEXT stops listing dead rows (row 10565, 2026-12-13 00:50 EST)

noema_next.py listed rows on frozen beats (B041–B048: she got 6111 GAPCLOSE-B042-R) and could list rows on old
letter aliases / MOVED tombstones and main-chat unit-PDF rows. Filter added: frozen beats, old-alias beats or
targets (beatids.is_old_alias), target files with `moved: true`, family UPDF* (main-chat PDF workers own them),
family TX on beats <= B065 (Units 1–6 transcripts locked, ALT only).

## CHECK (measured this run)
Regenerated plans/hq/NOEMA_NEXT.md 00:39 EST: skipped {'frozen': 16, 'main-chat unit PDF': 1}; 12 rows listed, top:
3254 LAYER-B063-2 (reserved JSON slot), 5219 TX-B086e (B086.5), 6046 REVIEW-UNITS-DEF, 0052 CTX-W-B052, 1823–1830 CTX-HAND B094.6→B097.1.
No B041–B048 row and no UPDF row in the list. Run time 31 s (was timing out in TLDR 22:10; not re-measured inside TLDR).

## STATS
STATS new_items=0 sourced_items=1 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no

## CLAIMS
1. Dead-row filter in noema_next.py: src plans/context/noema_next.py
2. NOEMA_NEXT regenerated without frozen/UPDF rows: src plans/hq/NOEMA_NEXT.md
