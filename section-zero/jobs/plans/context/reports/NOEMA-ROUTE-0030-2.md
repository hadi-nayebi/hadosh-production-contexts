# NOEMA-ROUTE-0030-2 — binary asset route for teammates' stage-inbox entries (row 10555, 2026-12-13 00:50 EST)

Noema could land JSON only; any new PNG her fragment referenced could not travel (sz-jobs pull-down is text only).
Now meta.json may list `"assets": [{"path","size","sha256"}]`; files go to Drive Noema folder → stage_assets
(1n0XHnPlG6y34oGvLMu0D197BoniSA-aw) → <JOB-ID>/<basename>. stage_inbox.py downloads, checks size + sha256,
validates fragment + files together and enqueues them in the same staging batch. Plain-string ids (reused assets)
are accepted and ignored. Asset-only entries allowed. Folders with SUPERSEDED.md and no meta.json are skipped.
Every rejection names the file and the exact change.

## CHECK (measured this run)
1. Planted unit test plans/tests/test_inbox_route.py: 4/4 pass (mirror lag held not rejected; wrong sha rejected with fix line; good asset + string id pass; path outside assets/ rejected).
2. Live Drive test (scratch inbox work/route-test-inbox, Drive stage_assets/ROUTE-TEST-1 and -2, 4x4 PNG 104 B):
   ROUTE-TEST-1 (fragment b102-109 + new asset def + upload) -> validator 9 -> 9, would enqueue fragment + PNG together;
   ROUTE-TEST-2 (wrong sha in meta) -> rejected "sha256 b2412d01fdb7.. on Drive != meta 000000000000.. -> re-upload the right file or fix meta";
   ROUTE-TEST-3 (asset def, no asset in meta) -> rejected "validator errors 9 -> 10 ... asset route-test-dot: file missing".
   ROUTE-TEST-1 was accidentally enqueued once by a non-dry run; removed from STAGE_QUEUE.jsonl + spool under queue.lock before any writer batch (batch 1804e05 holds 3 jobs, none ROUTE-TEST).

## STATS
STATS new_items=1 sourced_items=2 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no

## CLAIMS
1. Asset route implemented in fetch_assets/process: src plans/context/stage_inbox.py, plans/stage_inbox/README.md
2. Planted test passes 4/4: src plans/tests/test_inbox_route.py
