# J0113 — P101 + P100 render infrastructure (agent dbf38702, 04:24–05:25 EST)

Merged: b5710e3 on muse/section-zero-polish (branch muse/sz-tool-p101: 8e6b189, fee240c, sync 9e0f8b3, 0b61a78). Reviews J0123 PASS (1 must-fix → fixed), J0127 PASS (fee240c), J0130 PASS (0b61a78).
Local tools (not in git): tools/warm_png.py, tools/render_slot.sh updated (rollback copies in rollback/); tools/render_runner.py + render_request.sh copied from pipeline/wt. Runner running (plans/render_requests/runner.pid).

## What changed
- review.py: assets served by content (/cas/<sha1>), same bytes = same URL in every job worktree; bounded LRU byte cache (was unbounded); keep-alive of previous film's images; 409 if a file is rewritten after load; portfile names its root.
- warm_png.py: player hash only over player.html/player.js/audio.js and compared with the server's real root -> a live.js-only change no longer sends job checks to COLD capture2 (J0100, J0115 checks went cold this way).
- render_slot.sh: 2nd heavy slot when MemAvailable > 1.5 GB.
- sz_job.py (P100 parts, now merged alongside P103's pause/resume): see note below. render_runner.py: FIFO async requests, <=20-frame chunks, marks job READY.
- COMMON.md: rule "waits > 2 min release the worker".

## Measured
- Test server, 5 alternating scenes (wt, J0100, P091, J0113, J0100): assets re-sent per job scene 1,273 files / 42.4 MB -> 0 (0.2 MB once for J0100's 10 changed assets); load 41–62 s -> 32–41 s; holds 43–51 s (target <30 s NOT met). Identity: 5/5 B001–035 frames byte-identical (old server vs new, test and live server).
- render_slot.log fast lane: 03:00–04:35 68 holds, 18 killed at 120 s, 7,584 s waiting, median hold 76 s. 04:39–05:11 (test server live) 17 holds, 0 killed, 707 s waiting, median hold 50 s. 05:11–05:24 (merged server, fresh restart, load avg ~7) 7 holds, 4 killed (incl. the first cold load 108.7 s).
- P100 test on J0113 itself: request queued 05:16:21, job paused 05:16:55, runner ran it, marked READY 05:18:32 (worker wait 0 min instead of ~2 min in slot). The render was killed at 120 s by the cold first load, but the frames were written and are identical.

## Not done / follow-ups
1. Load is now CPU-bound inside the page: player Scene.build awaits two image decodes per image node one after another (~2,000 sequential decodes). 32–41 s idle, 90–120+ s under load ~7. Fix needs a generic player change (parallel or lazy decode) = its own PLAN + REVIEW (player change makes unsynced job checkouts cold until synced).
2. Reload still counts against the 120 s fast cap. Options: warm_png preload via heavy lane, or fast-lane cap excluding load. Not built.
3. browser.new_page() makes a new context each time (viewport change) -> loses the page cache -> all assets re-sent. Reuse one context.
4. sz_job.py: P103 (fca64fb, merged 05:12) replaced my job pause/ready/resume with its own (no --wait; resume makes a new row). My `job waiting`, R1 auto-ready and state files are gone from the live tool; the runner still calls `job ready <J> --note` which P103 supports. Pause reason (render|lock|review|input) only lives in the resume note now.
5. Open minors from reviews: runner stop doesn't kill child renders; pid reuse; pause note overwrites; took includes paused time.
