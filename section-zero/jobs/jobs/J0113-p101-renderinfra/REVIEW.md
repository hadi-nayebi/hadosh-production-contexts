# REVIEW of J0113 (P101 + P100 render infra): reviewer 3eb49fff, job J0123

**Verdict: PASS.** Rendered pixels are unchanged and the serving changes are correct. One must-fix (M1) is in the new async runner: fix it before real jobs depend on `render_runner.py`.

## What I checked myself
- **Identity:** `cmp before/*.png verify/ident/*.png` showed all 5 frames byte-identical (00300, 02850, 03600, 06330, 07000).
- **Compile and syntax:** `py_compile` passed for review.py, render_runner.py, sz_job.py and local/warm_png.py. `bash -n` passed for render_request.sh and local/render_slot.sh.
- **Asset types in the B001–035 joined scene:** 1561 .webp, 78 .png, 43 .wav, 1 .svg, 1 .mp3. None has an upper-case suffix or a `?query`. The only SVG (crt-llm.svg) uses only an internal `#g` reference, so moving it to `/cas/` breaks no relative links.
- **Content types:** `mimetypes` gives webp→image/webp, png, wav→audio/x-wav, mp3→audio/mpeg and svg→image/svg+xml, all correct. The type comes from the real backing file, so it matches the old path serving.
- **Evidence:** verify3 shows 0 assets re-sent after the first load (10 assets / 0.2 MB once for J0100's changed art). verify2 shows the old behaviour: 1273 assets / 42.4 MB per scene.

## Findings
1. **No path traversal via `/cas/` (OK).** In review.py:77-80, the digest is only used as a dict key in `_cas`. The file served is whatever `_digest_of` saw while serving a scene JSON, and that is already inside FS_ROOTS. Unknown digests return 404.
2. **No cache key collisions (OK).** In review.py:50-80, CAS entries use the key `('cas', d)` and filesystem entries use `(path, mtime)`, so the two namespaces can't collide. sha1 truncated to 20 hex characters (80 bits) is enough here.
3. **Digest map (OK, with one gap).** The digest key in review.py:58-64 is `(dev, ino, mtime_ns, size)`, so an in-place rewrite gets a new digest on the next JSON serve. **The gap (recommended, low risk):** the `/cas/` miss path (review.py:80) reads `_cas[d]` without re-checking it. If that file is rewritten in place between the JSON serve and the asset fetch (hard-linked worktrees make this possible), the new bytes are cached under the old digest. That entry stays wrong until the LRU evicts it, and the browser marks it `immutable`. The old `(path, mtime)` key healed by itself in the same situation. Suggested fix: store the stat key next to `_cas[d]`, and return 404 (or re-hash) when it no longer matches. This is a narrow race, not seen in the evidence.
4. **LRU (OK).** `_cached` (review.py:50) is bounded by MUSE_REVIEW_CACHE_MB and always keeps at least one entry. A scene is about 42 MB against a 320 MB cap. Playwright sync route handlers run on the server's single locked thread, so it doesn't need thread safety.
5. **KEEP_JS (OK, no pixel effect).** The compiled JS regex is `/url\("?([^")]+)"?\)/`, which is correct. It creates off-DOM `Image` objects only and doesn't touch `#stage`. It is bounded by KEEP_FILMS=1.
6. **warm_png (OK).** warm_png.py:33 hashes player.html, player.js and audio.js. player.html loads only those two scripts plus inline code, and player.js has no dynamic script or import loading. warm_png.py:61-62 compares against the portfile's `root`. A failed portfile read goes to `cold()`, which calls `execv`, so `pf` is never used undefined.
7. **render_slot (OK).** render_slot.sh:75 re-reads MemAvailable on each call. Note: the gate is memory-only. On 1.5 CPUs, two heavy holds will slow each other down. Watch the hold times in render_slot.log.
8. **sz_job ledger columns (OK).** Header: 0 job, 4 agent, 9 status, 10 effective, 13 note, 14 assignee. `job_update` pads short rows and inserts the effective column into old 13-column rows. `job_resume` (sz_job.py:209) writes `c[9]` without padding, which is still correct for both widths. Minor issues:
   - `job_pause` (sz_job.py:192) writes the state file before checking that the job exists, and it doesn't check that the job is running. It can pause a done job.
   - The pause note replaces the previous note.
   - The `took` time on `job end` includes the paused time.
   - `job_waiting` (sz_job.py:227) shows no note for old 13-column rows.
9. **Runner `take()` (OK).** The rename from pending to running happens under `_take`, and request files are created atomically (render_request.sh:18-19 writes .tmp then renames). `recover()` only re-queues entries whose runner pid is dead, so it won't re-queue live requests. Two edge cases (minor):
   - pid reuse can leave an entry stuck in running/.
   - `stop` sends SIGTERM to the runner only. Its render_slot children keep going, and a later `start` re-queues their requests, so they run twice. Suggested fix: `os.killpg` on stop.

## Must-fix
- **M1: the runner can leave a job PAUSED forever.**
  - `job_left()` (render_runner.py:70-71) globs pending/ and running/ without holding `_take`. If another lane thread renames a file mid-glob, `read_text()` raises FileNotFoundError. It can also read a running/ file in the middle of the non-atomic `dst.write_text` at line 65, and `json.loads` fails.
  - Any exception inside `run()` is swallowed by `lane_loop`, so `job ready` is never called. Examples: a missing `cwd`, `--only` as the last argument, or the job_left error above.
  - In the cwd and argument cases, the request also stays in running/ with no done/ file.
  - Fix:
    - Make `job_left` tolerate files that vanish or are partly written (try/except per file, or hold `_take`).
    - Write running/ files atomically (tmp then rename).
    - Wrap `run()` so every request ends in done/ (rc=-1 plus the error) and the job_left/ready check still runs.

## Re-review fee240c: reviewer 17374782, job J0127 (2026-12-11 05:00–05:02 EST)

**Verdict: PASS for fee240c2c78121b3696347af956f4c8b04ae819a.** M1 is fixed and the recommended /cas/ and job pause fixes are in. One new follow-up (R1, below) does not block integration.

### What I checked myself
- **Commit identity:** branch `muse/sz-tool-p101` head is `fee240c` (GitHub API). The commit changes review.py, render_runner.py and sz_job.py. All three are byte-identical (`cmp`) to `wt/`.
- **Compile:** `py_compile` passed for wt/tools/render_runner.py, wt/system/capture/review.py and wt/tools/sz_job.py.
- **M1, every part fixed (render_runner.py):**
  - `job_left` (79-81) holds `_take` and reads files through `_read`, which returns None for a vanished or bad file.
  - running/ and done/ files are written through `_write` (tmp file, then `os.replace`) at lines 65 and 97.
  - `run()` (84-103) puts the whole chunk loop in a try. Errors give rc=99 and a `runner error` line in the log. done/ is then always written, the running/ file is unlinked, and the job_left→ready check always runs.
  - `chunks()` (51) returns the command unchanged when `--only` is the last argument. `run()` (90) guards RENDER_FRAMES the same way.
- **Runner test with fakes** (RENDER_REQ_DIR=/tmp/rr17374782/q, fake slot and sz_job, RENDER_CHUNK=2; the real queue was not touched). Four requests were queued.
  - JX `--cwd /nonexistent`: done rc=99, log shows `runner error FileNotFoundError`, `job ready JX` called.
  - JY `--only 1,2,3,4,5`: 3 chunks (1,2 / 3,4 / 5), rc=0, ready called.
  - JZ with a trailing `--only`: ran as one command, rc=0, ready called.
  - JW `false`: rc=1, ready called.
  - At the end, pending/ and running/ were empty and done/ held 4. `stop` worked.
- **/cas/ (review.py 57-83):** `_cas[d] = (p, k)`. A miss compares the current `(dev, ino, mtime_ns, size)` with k and answers 409 `asset changed: reload` if they differ. Otherwise it returns 404 or the bytes as before.
  - What remains is a microsecond window between the stat and `read_bytes`. That is acceptable.
  - After a rewrite, an already-cached correct entry also gets 409. That is conservative and correct, because a reload sends the new digest.
- **sz_job job pause (192-201):** now exits if the job is not in the ledger, or if its status is not running, ready or paused*. A done job can no longer be paused.

### R1, follow-up (recommended soon, not blocking fee240c): a fast render can finish before `job pause`
The documented flow is `render_request.sh`, then `job pause`. If the runner is idle and a fast-lane request finishes in a few seconds, before the worker calls `job pause`:
1. The runner's `job ready` sees `running` and prints "not paused: unchanged" (sz_job.py:206).
2. The worker then pauses the job, and nothing ever marks it READY.
3. The job stays paused, which is the same symptom M1 was about.

Fix (small): in `job_pause` with `--wait render`, look in RENDER_REQ_DIR pending/ and running/ for requests with this job id. If there are none, set the job straight to `ready`. Alternative: the runner re-checks `paused(render)` jobs that have no outstanding requests on each idle loop. Until then, `sz_job.py job waiting` will show such a job under PAUSED with no matching request in the queue.

### Earlier minors still open (not must-fix)
- `stop` sends SIGTERM only to the runner, not to the process group, so after a restart a request in flight can run twice.
- pid reuse can make `recover()` skip a stale running/ entry.
- The pause note replaces the earlier note.
- `took` includes paused time.

## Re-review 0b61a78 (J0130, reviewer da22bb80, 2026-12-11 05:07–05:10 EST): **PASS**

Head `0b61a7887d5694c7e468d77f87568ac4f8a54439` on muse/sz-tool-p101. Checked through the GitHub API (custom.github-pat); files fetched into /tmp/rr0130.

**Sync 9e0f8b3 (merge of integration a7d3709 into fee240c)**
- GitHub compare `a7d3709...0b61a78`: ahead 4, behind 0. Only 4 files differ from the integration head, all J0113 files: system/capture/review.py (+55/−11), tools/render_request.sh (added), tools/render_runner.py (added), tools/sz_job.py (+67/−1). No integration change is lost.
- tools/sz_job.py, integration head vs this head: the diff only adds lines. It adds the docstring for pause/ready/resume/waiting, STATE/_state, job_pause/job_ready/job_resume/job_waiting, the R1 block and the argparse/dispatch lines. Its single `<` line is `js.add_parser('audit')`, which is extended to `…; js.add_parser('waiting')` and not removed.
- Integration's change is kept in the merged file. In `integrate` (now line 396), the review check is `rows[0][11] + ' ' + rows[0][13]` (a7d3709), where fee240c had `rows[0][-3] + rows[0][-1]`.
- fee240c vs 0b61a78: review.py, render_runner.py and render_request.sh are byte-identical. sz_job.py differs only by the integrate line above and the R1 block. The other changes from the merge (validate_scene.py, voice_variants.py, player/audio, CHANGELOG, HQ.json, voice wavs) are the integration branch's own work.
- The local copy wt/tools/sz_job.py and wt/system/capture/review.py are identical to the head. pipeline/wt/tools/sz_job.py is identical to integration a7d3709.
- py_compile passes on sz_job.py, review.py and render_runner.py. `bash -n` passes on render_request.sh.

**R1 fix (job_pause, lines 202–208)**
- Logic: after the pause row is written, for `--wait render` the fix scans `$RENDER_REQ_DIR` (default POLISH/plans/render_requests) pending/ and running/ for `*.json` with `job == jid`. An unreadable file counts as outstanding, so the job stays paused. If no request is left, it calls `job_ready`. Both use the same directory and key as the runner's `job_left`.
- Race check: a request moving pending→running between the two globs is still seen, because running/ is scanned after pending/. If the runner finishes between the row update and the scan, its `job ready` sets ready and the pause's `job_ready` prints "not paused: unchanged". Either way the job ends READY. The runner writes atomically (tmp + rename/os.replace), so a half-written file is never read. The `*.tmp` names don't match the `*.json` glob.
- Temp-ledger test: harness with m.POLISH/JOBS/STATE set to /tmp/rr0130/T, run on a copy of JOBS.md. The real JOBS.md was not written by the test.

| case | result |
|---|---|
| empty RENDER_REQ_DIR | ready ✔ |
| RENDER_REQ_DIR unset, default dir absent | ready ✔ |
| own request in pending/ | paused(render) ✔ |
| own request in running/ | paused(render) ✔ |
| only another job's request | ready ✔ |
| malformed request json | paused(render) ✔ (conservative) |
| `--wait lock` | paused(lock) ✔ (check only applies to render) |

**Must-fix:** none.
**Nits (not blocking):**
- (a) The loop variable `d` shadows the state dict `d`. It is harmless because `d` is not used after the loop.
- (b) If a worker calls `job pause --wait render` before it has queued its request, the job goes READY at once. This matches the documented order (request first, then pause), but the docstring could say so.
- (c) A malformed request file keeps a job paused until someone removes it. `job waiting` will show the job.
- The earlier minors listed above are still open.
