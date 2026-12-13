# NOEMA-ROUTE-0030-1 — Noema's stage-inbox entries were rejected by Ravi's stale mirror; fixed and landed (row 10545, 2026-12-13 00:55 EST)

Root cause: stage_inbox.py validated on work/alt-wt, frozen 2026-12-11 21:15 (b056-060 9,974 B vs staging 362,894 B; no assets/).
Every fragment built on current sz-next showed false "new" errors (missing PNGs, contiguity) and was rejected:
LAYER-B055-2 (19:11; it later landed 19:53, stale rejection) and LAYER-B059-1 (22:59). All 21 "missing" PNGs exist on sz-next.
Fix: plans/context/inbox_val_mirror.py keeps work/inbox-val equal to the staging blob map (hardlink seed, budget-gated blob GETs);
stage_inbox.py syncs it before validating, HOLDS (never rejects) on mirror lag, validates against staging + queued spool, --reprocess JOB.
Second casualty restored: asset computer-origin-halo (PNG exists at assets/computer/b052/origin-halo.png) had been dropped by row 3206
for the same stale reason -> 6 halo validator errors on staging; re-added in b051-055.json.

## CHECK (measured this run)
1. Staging batch 1804e05 on muse/sz-next, 2026-12-13 00:39:25 EST: 3 jobs, 3 files, conflicts 0 (hidden_files/stage/LOG.md; ledger plans/jobs/ledger/stage-20261213-003925.json):
   LAYER-B059-1 (author noema, row 3229, validator 15->15), NOEMA-ROUTE-0030-1 halo (15->9), LAYER-B063-B065-1 (author noema, 9->9).
2. Landed b056-060 (blob 1050da24) vs Noema's base d59f1bab (= work/7182-root copy): structural diff = exactly one added key /beats/B059/visual/space_layer.
   No player/JS/HTML file in the tree reads "space_layer" -> picture identical by construction. Identity render x2 (capture2 --only, heavy lane) was still running at report time.
3. Staging validator after batch: 9 errors, all pre-existing (B051/B056 contiguity; variants alt-b051..b055 fork/rejoin).

## STATS
STATS new_items=1 sourced_items=3 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=3 plan_ready=no

## CLAIMS
1. Three entries landed in staging 1804e05, 0 conflicts: src plans/jobs/ledger/stage-20261213-003925.json
2. LAYER-B059-1 changes one key only: src plans/stage_inbox/_landed/LAYER-B059-1.json
3. Mirror sync + hold logic: src plans/context/inbox_val_mirror.py, plans/context/stage_inbox.py
