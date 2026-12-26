# REV-RENDER-RECOVER — review of RENDER-RECOVER-DEAD

Reviewer: REV-RENDER-RECOVER (d1b32311), 2026-12-25 03:19–03:24 EST.
Commit reviewed: `2911f67` (roles/render_wrangler.py, renderstat.py,
roles/render-target.json, roles/test_roles.py).

## Verdict

| Job | Verdict |
|---|---|
| RENDER-RECOVER-DEAD | **right way** |

## Why right way (independent research)

The method is the professional render-manager pattern, scaled to one machine
and one Blender slot:

- **Failure detection by lost heartbeat, then requeue.** Flamenco (Blender's
  own render manager) gives tasks explicit statuses; a task failed by a
  worker becomes `soft-failed` and is requeued, and the manager has
  `worker_timeout` / `task_timeout` for how long it may go without hearing
  from a worker (https://flamenco.blender.org/usage/jobs-tasks-commands/).
  Deadline likewise marks a worker *stalled* when it stops reporting back,
  and the job's tasks are requeued
  (https://docs.thinkboxsoftware.com/products/deadline/10.4/1_User%20Manual/manual/job-monitoring.html).
  Here there is no worker agent to heartbeat, so process presence for the
  target .blend is the heartbeat equivalent, and the "requeue" is the exact
  restart order. That is the right substitute at this scale, not an
  improvisation.
- **First-poll wake for a hard failure; hysteresis only for noisy metrics.**
  A missing process is a fact, not a measurement, so no 2-poll wait; the
  slow/contention/drift rules keep their 2-poll streaks. The 03:08 incident
  (VM replaced, render killed at frame 626, no rule fired) is exactly the
  failure this closes, and the known-bad proof reproduces it: HEAD code on
  the same dead input gives only generic `slot_idle`.
- **Idempotent resume, placeholders deleted first.** Blender's manual
  documents the no-overwrite + placeholder "primitive render farm"
  (https://docs.blender.org/manual/ja/2.81/_sources/render/output/settings.rst.txt);
  its known catch is that a crashed frame's empty placeholder is skipped
  forever on resume, so the recovery step is delete zero-byte/undecodable
  files, then re-render — Blender skips finished frames
  (https://www.blender.farm/blog/blender-image-sequence-to-video). The order
  text does exactly this, in that order, with the live placeholder count,
  then the one exact `restart_cmd` from the single target file
  (roles/render-target.json) instead of a command reconstructed from memory.
- **Done frames are proven, not counted by name.** `frame_done` requires
  >1000 bytes, PIL verify + full decode, expected size, RGB/RGBA — the same
  test as assembly — so a placeholder can never read as a finished frame.
  Boot-time (`btime`) change naming the VM replacement is sound root-cause
  evidence in the wake message, and the flock-waiter case (queued render
  whose wrapper names the .blend) correctly stays silent, as does a Blender
  session on another file *not* hiding a dead render (other-file test).

## Evidence re-run by reviewer (serial, under cpu.lock, render untouched)

- `roles/test_roles.py` **52/52 PASS** (9 DEAD/placeholder checks included).
- Live dry-run (`--dry`, scratch state): silent, 755/1356 done, placeholders 1
  (the frame writing), boot_t recorded — no false wake on the live render.
- Reviewer probes on `evaluate()`:
  1. unrelated cmdline merely naming the .blend → DEAD masked (flag 1);
  2. dead before first done frame, render job running → **no active
     condition at all** (flag 2);
  3. partial frames but no running render job in register → `dead:U1`
     still fires (flag 2, other side);
  4. still dead 1 h later → no new wake (flag 3);
  5. blender process present, no new frames for 1 h → `stalled:U1`
     (stopped/zombie blender is covered);
  6. flock waiter naming the .blend → silent (intended).

## Flags (verdict unchanged; follow-up registered)

1. **Cmdline match is substring-only.** Any process whose cmdline contains
   the .blend basename (a `sha256sum`, an editor, a long grep) counts as the
   render and masks DEAD for that poll. Tighten to a cmdline that also
   names the blender binary or the flock/timeout wrapper.
2. **Expectation is inferred from frames on disk, not from job state.**
   Professional managers know a job is *active* (Flamenco/Deadline job
   status); here `done > 0` is the proxy. Both error directions exist
   (probes 2 and 3): death before the first done frame wakes nothing
   (the running render job is not in `blender_waiting`, so no slot_idle
   either), and a stale target with partial frames orders a restart nobody
   admitted. Gate DEAD on a running render job for the target unit in
   jobs.json (RENDER-S1 is exactly that record), keeping frames as
   corroboration. This also removes the need for the `done > 0` guard.
3. **No repeat wake.** DEAD wakes once; if the restart fails silently or
   the wake is missed, nothing re-wakes (compare Alertmanager repeat
   intervals; the auditor's repeat ×2 does not cover wrangler keys).
   Re-wake a still-dead render after e.g. 30 min.
4. Minor: `placeholders = glob count − done count` also counts wrong-size
   or extra-pattern files, so the number in the order can overstate the
   files matching its own delete criteria (< 1 kB or fail decode).

Follow-up `WRANGLER-DEAD-EXPECT` (ops/system/U1, scheduled) covers flags
1–3. None of the flags affect today's live render: the condition that
mattered on Dec 25 03:08 now wakes on the first poll with the correct
recovery order.
