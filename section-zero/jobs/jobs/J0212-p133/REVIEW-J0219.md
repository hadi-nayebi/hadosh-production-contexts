# REVIEW J0219 of J0212 (P133 + P134 tooling) — verdict: **PASS**
Reviewer fe0e3707 (not the author a41dd203). Reviewed `muse/sz-tool-p133` @ **bc07f1a** (branch head = bc07f1a, checked on GitHub). 07:52–08:02 EST.
Files fetched from GitHub at bc07f1a = byte-identical to `plans/jobs/J0212-p133/wt/tools/`. Base b001761 copies = `pipeline/wt/tools/`; live head is now f5b579d and none of the 5 touched tools changed between b001761 and f5b579d (integrate will be clean).

## Checks
| check | result | evidence |
|---|---|---|
| No command/argument removed or changed | PASS | argparse line diff base→new: only `+job lock`/`+job unlock` (`--lock` required), `+resume --of`, `+resume --lock`. render_runner subcommands identical; render_request/render_slot args identical. |
| ensure never inside a render-slot hold | PASS | render_slot.sh:33-36 runs `render_services.sh ensure 7>&- 9>&-` before ticket/lock; test S8 "started services do not hold the slot lock". |
| no double start | PASS | `flock -n` on plans/render_services.lock (render_services.sh:41-42) + `warm_starting` pgrep guard (:28-30); test S4 (2 concurrent callers → 1 runner, 1 warm start). |
| pid-reuse safe | PASS | render_services.sh:22-27 checks `/proc/<pid>/cmdline`; render_runner.py:44-51 `alive(pid, 'render_runner.py')` used in recover/start/stop/status; tests S1, S7. |
| no fixed warm port | PASS | port only read from port file (`MUSE_REVIEW_PORTFILE`, default /tmp/muse-review-server.json); never written or assumed. |
| fast no-op when both up | PASS | render_services.sh:39 fast path before any lock/mkdir; S3 363 ms on my run (author 172 ms) under concurrent test load. |
| sync/integrate never force-push | PASS | only ref write is `PATCH refs … force: False` (local_merge); GitHub `/merges` otherwise. |
| local merge refuses real conflicts, nothing written | PASS | local_merge collects `bad` and `sys.exit`s before tree/commit/ref writes; test B3 "refused with the file named; branch + worktree untouched". |
| refresh_wt only moves prev-head-tracked, now-dropped files to wt_before/; untracked untouched | PASS | `removed = old ∩ tracked ∖ new ∩ exists`; no previous head → nothing removed; `--dry` exits before any write (also before writing .wt_state.json). Dry run on real wt: `head f5b579d … differ/missing 0 removed on branch 0`. |
| no video JSON / player / HQ.json / other branches | PASS | diff touches only the 5 tools + refresh_wt.py; local_merge skips `NEVER` (HQ.json); tests use scratch refs, deleted (no stray test refs found on GitHub). |

## Tests (re-run by me)
- `test_p133.sh` → **17/17**
- `test_p111.py` → **ALL PASS (14)**
- `test_p134.py` → **20/20**, scratch refs deleted

## Minor notes (non-blocking, not defects of the stated scope)
1. render_services.sh:28-30 `warm_starting` = `pgrep -f "review.py serve"`: any unrelated process whose command line contains that string (e.g. a shell running a command that mentions it) suppresses the start. Fails safe (no double start) but could skip a needed start once; the next call retries. Could match `^…python.*review.py serve$` instead.
2. sz_job.py merge3: a diff3 hunk whose base part is only blank lines counts as insert/insert (`.strip()`), so those blank lines are dropped. Cosmetic.
3. local_merge uploads merged blobs before it knows every file is mergeable; on refusal they are unreferenced blobs (no ref/tree/commit), so "nothing written" holds for refs.
4. integrate forward merge now uses gh_merge, which can `sys.exit` on a provider error AFTER the integration commit exists (old code just printed the status). Integration itself is unaffected; the forward merge can be re-run by `sync`.
5. EXE says render_runner "watchdog" also checks cmdline: there is no watchdog alive() call; start/stop/status/recover do. Doc wording only.
6. refresh_wt `os.replace(p, wt_before/rel)` overwrites an older backup of the same path (same as the existing update path).
