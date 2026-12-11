# Keep muse/sz-jobs = local plans/ (text), drift 0 — SWEEP-SYNC-1715, 2026-12-11

GitHub branch `muse/sz-jobs` (prefix `section-zero/jobs/plans/`) is the shared copy every agent reads.
Check: `python3 plans/context/syncdiff.py` → per-folder same / different / missing. Target: 0 / 0 everywhere.
Push drift: `python3 plans/context/syncdiff.py --push --id SWEEP-<HHMM> --author ravi`
(one commit, author+committer "Muse (Ravi)", non-force, re-bases when the branch moves; a file whose
last remote commit is newer than the local mtime is kept as remote and reported, never overwritten).

## Why it drifted (measured 17:13: 106 different, 249 missing of 2,801 text files)
1. Only `jobcommit.py` pushes, and it only pushes the job file + the beat file(s) of that job + `--files`.
   Never in its path: playbooks/ (32 of 33 missing), knowledge/ (34/34), plan/ (20/20), condensed/ (9/9),
   top-level plans/*.md (34/35), context/*.json (B0xx.json), context/reports/, tools (.py).
2. Local-only rewrites by helpers: `jobviews.py` rewrites each job file's body note line to match its
   view line (e.g. 2135.md "done 16:46" local vs "done-partial 15:52" remote); `beat_fm.py` rewrites
   every beat file's front matter (`updated:` line). Neither commits.
3. Final flips without a final commit: e.g. 2213/2216 `done` locally, `running` on GitHub — the worker
   or loop bookkeeping flipped status after its last jobcommit.
4. Timeouts before commit: RES-SCOUT-1642 created jobs 2268–2275 locally and was killed at 900 s
   before committing them.
5. Duplicate job ids: 2278 has `id: CTX-H-B009`, same as 0133. `jobcommit.py` finds the FIRST file with
   that id (0133), so 2278 was never committed. New-job creators must check the id is unused.
6. HQ (main chat) appends to `hq/HQ.json` and `context/STATS-NOEMA.csv` locally and never commits.

## Plan (zero drift)
- A. Last step of EVERY sz-ctx-loop run, every sz-ctx-resource-scout run, every sz-tldr-5min run, and
  every HQ turn that writes plans/: `syncdiff.py --push --id SWEEP-<HHMM> --author ravi`. Proposed cron
  change only — not applied (cron bodies are HQ/Context lane, need sign-off).
- B. TLDR shows the syncdiff TOTAL line; any non-zero diff/miss is red.
- C. `syncdiff.py --push` skips files touched in the last 120 s (in-flight: their own job commits them, so SWEEP never steals a running job's lines).
- C2. `jobcommit.py`: (a) refuse when two job files carry the same id (exit 1, print both); (b) after
  writing, run the helper rewrites (beat_fm / body note) BEFORE committing so they ride in the job commit.
- D. New-job creators (scout, loop) pick ids with a uniqueness check and commit the new file at creation.
- E. Old layout: `section-zero/jobs/{jobs,observe,playbooks,plan,...}` (1,113 files, outside plans/) is a
  stale copy from the P103 era. Other agents may read it by mistake → add a README pointer or remove it
  (needs Hadi/HQ decision; not touched).
