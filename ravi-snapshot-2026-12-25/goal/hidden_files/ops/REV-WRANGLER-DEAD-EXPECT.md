# REV-WRANGLER-DEAD-EXPECT — review of WRANGLER-DEAD-EXPECT

Reviewer: REV-WRANGLER-DEAD-EXPECT (c6f69b71), 2026-12-25 03:34–03:37 EST.
Commit reviewed: `8463f5a` (roles/render_wrangler.py, renderstat.py,
roles/render-target.json, roles/test_roles.py).
Flags under review: REV-RENDER-RECOVER flags 1–4.

## Verdict

| Job | Verdict |
|---|---|
| WRANGLER-DEAD-EXPECT | **right way** |

## Why right way (independent research)

All four flags are closed by the professional pattern, not by patching the
03:08 incident:

1. **Expectation from explicit job state (flag 2).** Flamenco jobs/tasks carry
   explicit statuses (`active` = assigned to a Worker; a worker-failed task is
   `soft-failed` and requeued —
   https://flamenco.blender.org/usage/jobs-tasks-commands/), and Deadline
   likewise tracks Queued/Rendering/Completed/Suspended/Pending/Failed job
   states and requeues tasks of a stalled worker
   (https://docs.thinkboxsoftware.com/products/deadline/10.4/1_User%20Manual/manual/job-monitoring.html).
   Here `render-target.json` names the register job (`RENDER-S1`) and DEAD
   gates on it being `running` for the target unit, with a `RENDER-*`
   fallback. Frames on disk are corroboration only: death before the first
   done frame now wakes, and a stale target with no running render job orders
   nothing (generic `slot_idle` only). Both directions probed below.
2. **Process identity, not filename mention (flag 1).** `is_render_cmdline`
   requires the .blend basename *and* a blender-binary token or a
   flock/timeout wrapper as argv0 naming blender (the lock file). The three
   flag examples (`sha256sum`, `vim`, `grep -r <blend>`) no longer mask DEAD;
   the real blender, flock waiter, timeout wrapper and the `bash -c`
   restart wrapper all stay silent. One residual below.
3. **Repeat wake (flag 3).** Alertmanager's `repeat_interval` resends a
   still-firing alert after a fixed interval
   (https://prometheus.io/docs/alerting/0.28/configuration/); here a
   still-dead render re-wakes after 1800 s, the timer resets on re-wake, and
   wake state clears when the render is alive again. Boundary probed:
   1799 s no re-wake, 1800 s re-wake.
4. **Count = the order's own delete criteria (flag 4).** Placeholders are now
   counted as files ≤1000 bytes or failing full decode; a wrong-size
   decodable frame is not counted (old glob−done said 3, new says 2 on the
   same fake folder). Done frames are known-good, so only non-done files get
   a decode check — no extra CPU beside the render.

## Evidence re-run by reviewer (serial, under cpu.lock, live frames untouched)

- `roles/test_roles.py` **64/64 PASS**; `roles/test_roles_fix.py` **47/47 PASS**.
- Live dry-run (`--dry`, scratch state): silent, 886/1356 done, placeholders 1
  (the frame writing) — no false wake on the live render.
- Reviewer probes (`scratch/rev-wrangler-dead-expect/probe.py`) on
  `is_render_cmdline`/`evaluate`:
  - `sha256sum <blend>` → not render; real blender / flock waiter / timeout
    wrapper / `bash -c` restart → render; blender on another .blend → not.
  - Dead at 0 frames with job running → `dead:U1`; stale target (no job) →
    nothing; named job `done` → nothing; unnamed target with running
    `RENDER-*` job → `dead:U1`.
  - Re-wake at exactly 1800 s, not at 1799 s; cleared when alive.
  - Finished render (1356/1356) with job still running → `finished:U1`,
    never DEAD.

## Flags (verdict unchanged; follow-up registered)

1. **Residual mask:** a cmdline containing the bare word `blender` as a token
   plus the .blend name still counts as the render
   (`grep blender unit1-final/Atelier-Ravi-GEN.blend` → DEAD masked for that
   poll). The token-anywhere match exists to catch the `bash -c` restart
   wrapper; the tight form is argv0/sequence-aware (argv0 basename in
   {blender, flock, timeout}, or a shell `-c` whose command sequence is
   timeout/flock … blender … <blend>). Impact is bounded — one 5-min poll,
   then DEAD fires — so this is a flag, not a redo. Follow-up
   `WRANGLER-CMDLINE-ARGV0` (ops/system/U1, scheduled) registered.
2. Minor: order text says "< 1 kB" while the count/delete criterion is
   ≤1000 bytes; and `progress()` compares `os.path.abspath(p)` against
   done-paths as globbed, so a relative target folder would decode-check
   done frames too (correct count, wasted CPU). Neither affects today's
   absolute-path target. Fold into the same follow-up.
