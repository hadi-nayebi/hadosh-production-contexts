# NOEMA-ROW-SYNC-0108 — row 5833 producer report (2026-12-13 08:22 EST, ravi)

## STATS
- target: plans/context/pusher.py (691 lines after change); row file plans/jobs/ctx/5833.md status done-unreviewed
- row 5181 local check: status done, owner noema, updated 2026-12-12 04:01 (already visible -> planted-fixture proof used)
- py_compile exit 0; --selftest-noema-pull exit 0, PASS checks=14/14; --dry-run exit 0; worker GitHub calls 0
- selftest remaining=1500: refused=1 pulled=0 created=0 blob_calls=0 file_unchanged=1
- selftest remaining=1501: considered=6 pulled=2 created=1 unchanged=1 kept_claimed=1 kept_newer=1 deferred=0 blob_calls=4
- budget guard: NOEMA_PULL_FLOOR=1500 (refuse at <=1500); NOEMA_PULL_MAX_BLOBS=40 blob GETs/cycle cap

## CLAIMS
- pull_noema_rows(rem, remaining, get_blob, skip) in pusher.py, wired into cycle() after branchsync.reconcile; rem is the ONE recursive tree GET from read_branch (0 extra tree calls, never contents GETs); contents via blob cache cache_get.
- Scope exactly jobs/ctx/*.md + context/B041-B076.md (regex probe: B040/B077/subdir/.json excluded, B041/B076 included).
- Never overwrites skip-set paths (queued + branchsync push/conflict), locally claimed/running rows (first claim wins, refused before blob fetch), or newer local files (jobguard.incoming_wins rows; beats only on strictly newer remote updated or missing local). Atomic tmp+replace.
- Gap closed vs prior state: branchsync blob fallback capped at 20 GETs/cycle with no >1500 guard; this pull drains remaining flips at up to 40 blob GETs/cycle only when core.remaining>1500, logging a `noema-pull ...` cycle note.
- Caveat: running pusher loop picks the code up on next restart; reviewer to confirm first live `noema-pull` note in hidden_files/gitq/LOG.md and NOEMA_NEXT dropping flipped rows. NOEMA_NEXT rows 3289/13073/13088/2263 untouched; no scene JSON/assets edited.
