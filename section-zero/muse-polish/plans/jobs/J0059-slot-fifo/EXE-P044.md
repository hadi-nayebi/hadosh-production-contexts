# EXE-P044 — render-slot FIFO fairness (J0059)

**Defect:** `tools/render_slot.sh` waiters retried `flock -n` every second; whoever woke first won. Measured: J0051 waited 4:25 and
never got the heavy lock; J0053 waited up to 343 s on fast; J0054 50–58 s per 5-frame render.

**Fix (standard FIFO ticket queue per lane):**
- Each call takes a ticket: counter `plans/render_queue/<lane>/.seq` incremented under `flock` on `.guard`; ticket file
  `<seq 8 digits>.<pid>` holds `pid start-time EST` + command (written tmp → mv).
- Only the lowest live ticket (lowest N with `RENDER_SLOTS=N` on heavy) may try the lock; it drops its ticket the moment it
  holds the lock, so the next caller becomes head. Chunked heavy renders re-queue at the back.
- Stale tickets: removed by the next waiter when the pid is gone or reused (start time in `/proc/pid/stat` differs); logged
  `STALE-TICKET removed …`. A killed waiter removes its own ticket (trap).
- Unchanged rules: fast refuses >40 frames (exit 64), fast killed at 120 s hold, heavy nice 19, heavy `OVER-HOLD` logged >120 s,
  warm-server warning, `.owner` file. Log columns unchanged; command column now starts `T<ticket>`.
- `jobwatch.py`: prints `queue fast: #1 T12 pid… (J0059) → #2 …` per lane, tags jobs `[queued fast#1]`, JSON `render_queue`.
- Swapped atomically (`cp` to temp → `mv`) at 02:00:34 EST; running renders untouched (old inode keeps running). Worktree
  wrappers already `exec` the canonical file, so every job uses it.

**Tests:** `test_fifo.sh` (run 3×, 10/10 PASS each): 4 concurrent dummy jobs per lane behind a blocker served blocker→1→2→3→4;
queue empty afterwards; dead-pid and reused-pid tickets removed; killed waiter leaves no ticket; fast refuse >40; fast kill past
hold limit; heavy OVER-HOLD. Output `test_out.txt`, log `test_render_slot.log`.
**Real traffic after swap:** 5-frame fast-lane render (capture2, live root, frames 2850,2865,3000,3600,3615) T7: wait 0 s,
hold 81 s, rc 0, 5 PNGs. J0058's ticket 8 (arrived 02:00:56) was served before my ticket 9 (02:00:59) — arrival order held
under real load. `jobwatch_demo.txt` shows queue positions live.
**Note:** J0058 logged six rc=2 / 0 s holds at 02:00:36–37 (its own capture2 runs failing from its run before 02:00:56; its
rerun on the new queue succeeded) — not caused by the queue.
**Remaining limit:** the queue makes waits fair, not shorter; total wait still = sum of holds ahead. Cold capture2 holds of
80–90 s per 5–15 frames on the fast lane are the next lever (warm server for capture2).
