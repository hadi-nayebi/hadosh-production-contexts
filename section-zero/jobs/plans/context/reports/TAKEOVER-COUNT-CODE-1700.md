# TAKEOVER-COUNT-CODE-1700 (row 55858) — report

2026-12-14 17:19 EST, owner ravi, json_writes 0, no GitHub calls.

## STATS
- files changed: plans/context/noema_next.py, plans/jobs/ctx/55858.md, this report
- self-test: PASS (6 pre-existing exclusion cases + release rows 53 + 4 planted R60 cases)
- real count before (17:17 old counter): done last hour 2/1057 owned
- real count after (17:19 R60): 1/10, reviewed 1/1 = 100%, bar not met
  (drop = 16:18 row ageing out of the 60-min window; both in-window rows were
  VISUAL compartment-JSON film-delta rows)

## CLAIMS
1. done_h counts ONLY film-delta rows + genuine different-worker review flips
   Noema performed; hygiene/restate/duplicate flips count 0 (CORE_RULES R60).
   Film-delta from front matter: explicit film_delta fm, else json_writes>=1,
   compartment/scene JSON, asset media, unit PDF/panels/transcript target, or
   LAYER*/VISUAL/ASSET/UPDF family; beat-context observe rows and unknown
   targets fail closed at 0. Genuine flip: effective yes/no + reviewer naming
   a noema worker + claimed_by stamped and a different worker.
2. Reviewed half computed in takeover_counts(), same 60-min window:
   owner:noema rows flipped with effective yes/no by a different worker;
   header/stdout print done/10, reviewed yes/total = %, bar MET/not met
   (need >=10 and >=5 reviewed at >=70%).
3. Planted test (--self-test): hygiene+restate+duplicate-flip+same-worker
   flip+ctx-only = 0; film-delta alone = 1; film-delta + genuine flip = 2;
   reviewed 4/5 = 80%. All PASS.

consumer-check: python3 plans/context/noema_next.py
NOEMA_NEXT: 0 rows · takeover R60 done last hour 1/10 (film-delta + genuine different-worker review flips only; hygiene/restate/duplicate = 0) · reviewed 1/1 = 100% (need >=5 at >=70%) · bar not met · 1057 owned · pending split R 131 / N 5
(dry-run at 17:19 EST; consumer TLDR/noema_next regen prints the same line and writes the R60 header into NOEMA_NEXT.md)
