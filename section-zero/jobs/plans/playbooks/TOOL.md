# TOOL: generic player / pipeline tool change (live.js, player.js, audio.js, sz_job.py, render tools)
Family: FIX (EXECUTE) or REVIEW. Output: `EXE-<J>` + tests. Land via `stage_writer.py enqueue` on muse/sz-next (no tool branches); it goes live with a 🔧 card if
Hadi can see or hear it, `--no-card "tooling only"` otherwise. Created by CND-5 (TOOL was a legacy category with no
playbook; 9 jobs condensed).

## Expected duration
Measured (CND-5): executions median **33:24** (5:03–117:29, n=5); reviews median **2:18** (1:29–4:32, n=4). Most of the
long tail was render/browser waits and merge conflicts, not code.

## Scope
Video-agnostic only: nothing about Section Zero goes in the tool (that's JSON/assets). One tool concern per job.

## Steps
1. Job start; pristine copy of the current muse/sz-next files you will edit (for `--base-from`).
   Work from a copy of `pipeline/wt`; never a fresh full download.
2. Write the failing test first, as the user meets it: headless Chromium at 412×915, a real tap on Play, mocks for the
   failure (blocked audio, an audio clock at 1.5×, a stuck start, a missing picture). Clocks: mock on
   `performance.now`; the VM's headless audio runs slow and hides fast-clock bugs (J0126).
3. Change the code; run old player vs new on every case; record BEFORE→AFTER numbers.
4. **Prove the label's promise, item by item.** A switch, mode or card goes live only when it does what its label says
   for every item it covers (P063 put "Ravi only" live while all 20 converted lines still played Hadi; Hadi caught it
   05:05). If the content isn't there yet, the feature isn't ready: hold it or say exactly what's missing on the card.
5. **Don't drop other tools' features.** Before integrate, diff every touched file against live head and list each
   command/function removed or changed; a merge that replaces another job's work must carry it forward (P103's
   `sz_job.py` replaced P100's `--wait`/`job waiting`/ready-if-renders-done without anyone noticing).
6. Multi-writer tools (sync, claims, locks): test against an in-memory fake branch with two writers; a partial pull may
   mark only the files it actually pulled as synced (J0129 caught a data-loss bug in J0116). A new rule that refuses an old
   command (P130: root lock outside integrate) breaks older tests that used it: run them unchanged, list the refusals as
   by-design, and run a copy with the new flag to prove the rest still passes. Scratch integration branches have no v1
   commit, so test integrate with `--no-card`.
7. Measure the job's target under real load (load average ≥7), not only on a quiet machine (J0137: <30 s met quiet,
   kills came back under load).
8. Separate REVIEW (`--of`), reviewed sha in its row (status lowercase `pass`), integrate, refresh `pipeline/wt`.

## Verification before done
Every case passes old→new with numbers; B001–035 identity frames byte-identical; normal path unchanged; no removed
commands unlisted; the label's promise proved per item.

## Lessons (edited in place, newest wins; condensed CND-5)
- Background/late paths (a file or start that resolves after the user acted): test the arrival BOTH before and during
  playback; J0199's lateload only arrived before Play, the mid-play restart was first proved by the reviewer (J0208 lateplay).
- First-push-wins claims: Git Data API `PATCH ref force:false`, no git push needed (J0116).
- Commits carry no exec bit (every tree entry is 100644) and `pipeline/wt` gets none: call helper scripts as
  `bash x.sh` and test with `-f`, and run the tests with the bits removed (J0212). Local copies under `polish/tools/`
  that workers call must be byte-identical to the branch after integrate (the branch render_slot.sh was an old version, J0212).
- Services a tool depends on: check "alive" by pid AND `/proc/<pid>/cmdline` (pids are reused after a VM restart), start
  them from the tool itself before any lock hold; this VM has no user systemd or crontab (J0212).
- GitHub returns an empty body on 204 (merge no-op): pre-check `/compare` before calling merge, or the JSON reader
  crashes (J0198/J0212). Scratch test branches: unique name per run, created fresh, deleted after, never force.
- A new failure class found in a live check becomes a live-player check step in this playbook (J0103: audio start
  blocking Play → step 2 mocks).

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "TOOL: ..." --deliverable <link>` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: per-tool branch → stage_writer on sz-next
- 2026-12-12 SWEEP-0135-B: removed: branch cut from live head → pristine sz-next copy
