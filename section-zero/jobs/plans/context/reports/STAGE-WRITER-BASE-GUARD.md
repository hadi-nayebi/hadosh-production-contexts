# STAGE-WRITER-BASE-GUARD (row 5566) — report, 2026-12-11 23:48 EST

Defect: context/stage_writer.py enqueue() set base = rem.get(rel) = staging blob at ENQUEUE time, so a worker that built on an older copy always "matched" and its snapshot overwrote newer staging work at landing (near-wipe of EXEC-B040 in b036-040.json, found 23:43 by ATOM-SPACE3D).

## Change (stage_writer.py, +86/-10 diff lines; ledger/write_ledger byte-identical, author positional fix kept)
- `enqueue ... --base <rel>=<gitsha>` (repeatable, rel may carry section-zero/muse-polish/ prefix) and `--base-from <pristine dir>` (blob sha of <dir>/<rel>).
- Check + append now under ONE QLOCK. Current blob = newest QUEUED copy of rel (queued_heads()), else state.json rem.
- base != current → `REFUSED STALE BASE <rel>: you built on <a> but current is <b> [where]`, exit 5, whole entry refused, nothing spooled.
- Shared path (basename section-zero-b001-035.final.json, or system/scenes/section-zero/*.json) existing, no base → exit 6.
- Other existing path, no base → WARNING on stderr, base = rem.get(rel) (old behaviour). New files: no base needed.
- Env STAGE_HID overrides the state dir (tests only). Writer cycle, plan() latest-wins, conflict logging untouched.

## Test evidence (STAGE_HID=/tmp/swtest/hid, 0 GitHub calls, real writer not run, real STAGE_QUEUE.jsonl untouched)
old=673e9dd (pristine) new=f02eeed (staging rem)
- (a1) stale --base → exit 5 `REFUSED STALE BASE system/scenes/section-zero/b036-040.json: you built on 673e9dd… but current is f02eeed… [staging muse/sz-next (state.json rem)]`
- (a2) stale --base-from pristine → exit 5 (same message)
- (a3) shared path, no base → exit 6; queue lines after refusals 0, spool dirs 0
- (b) matching base (prefixed rel) → exit 0, queued T-MATCH base f02eeed
- (b2) base = staging but a newer QUEUED copy exists → exit 5 `current is 193b80d… [queued by T-MATCH (spool path)]`
- (c) non-shared no base → exit 0 + `WARNING no --base for assets/a.txt: recording current e25f181… as base`
- (c2) new file no base → exit 0, base null
- plan(): lands all 3 paths, conflicts []; with staging moved under assets/a.txt → conflict (T-NOBASE, assets/a.txt) still logged.
- is_shared: root json True, fragment True, asset png False, fragment-dir .md False.

## Also
- WORKER_BRIEF.md: new STAGING line (flag usage, pristine snapshot first, exit 5/6 meaning).
- LESSONS.md L-027 + HQ lesson-L-027 (hq_append, messages 293).
- Caveat: the running staging writer (pid via pusher_supervise) need not restart for this (enqueue runs in each worker's own process), but workers mid-job that enqueue a shared JSON without a base will now get exit 6 and must add --base/--base-from.

✅ Fixed: stage_writer base read at enqueue time (stale builds overwrote newer staging) → base = blob worker built from, stale refused exit 5, shared paths require it (7 temp-state tests pass, 0 GitHub calls).
