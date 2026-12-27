# SYS-CPULOCK-NO-RENDER-NO-QUEUE

The cpulock queue protects a running render. With no render running it
serialised every heavy step against its siblings and each job re-queued per
step (register evidence on the job: 117.2 excess video min in the measured
window, Blender free).

## Known-bad first

from PROJ `python3 work/sys-cpulock-no-render-no-queue/probe.py` against the
pre-fix wrapper (probe-before.log): a step beside a sibling holder timed out
rc 125, and two sibling sleeps serialised to 4.48s. No render detection
existed at all.

## Fix

- `kit/cpulock.py`: `render_processes()` — executable basename `blender`
  (argv0 fallback where exe is unreadable) AND a render flag
  (-a/--render-anim/-f/--render-frame) before the `--` separator. Never a
  cmdline substring: a shell naming blender/render queues nobody, and a
  Blender dump/build session (no render flags) does not queue either.
  `queue_needed()` consults it; SZ_CPULOCK_RENDER=1/0 forces queue/no-queue,
  any other value refused by name.
- `render-slot/cpulock`: no render = run at once without the exclusive
  queue (the caller's nice is inside the command, unchanged); render
  running = the priority queue exactly as before. Library `acquire()` still
  always queues: kit/ci.py serial mode calls it only while a render runs.
- worker_build "Heavy steps" (the rule's one home) carries the no-render
  clause in the same job.

Boundary, named: a render admitted after the check (mid-step) is not
protected from that step; the next cpulock call queues. A render launched
only through a --python script with no render flags reads as a script
session, matching blender_detect's activity rule; every render launch here
uses -a/-f. Raw `flock cpu.lock` callers still queue always: census.log
names the live ones (cron bodies need Hadi's yes to edit, already listed in
worker_ops; skill/ops mentions are the retired-form warnings, not run-lines).

## Proof

from PROJ `python3 work/sys-cpulock-no-render-no-queue/probe.py` (probe.log):
probe: 10 passed, 0 failed — no-render step runs beside a holder and
siblings overlap; forced render queues with -w honoured; planted render
identity (compiled sleeper named blender, -a) queues and critical beats
queued normals; mention-only shell does not queue; dump session is not a
render; bad override refused by name.

from PROJ `python3 kit/test_cpulock.py` (test.log): cpulock: 67 passed,
0 failed — identity plants over a fake /proc (flags after --, flock wrapper
mention, notblender, blender.py, deleted binary, zombie, pid filter),
queue_needed force/refusal, no-queue wrapper beside a held lock, and every
pre-existing priority/timeout/wrapper case (forced queue, hermetic).

from PROJ `python3 kit/test_ci_render_detect.py` (consumer.log): ci
render-detect + serial lock: 81 passed, 0 failed.

from PROJ `python3 work/sys-cpulock-no-render-no-queue/census.py`
(census.log): library acquire calls 2 (kit/ci.py serial mode); wrapper
mentions in skills 7, cron bodies 1, ops code 7; raw flock cpu.lock in cron
bodies 2; register jobs whose overrun_cause names cpulock/cpu.lock/queue:
39.

Diff vs pre/ is confined to kit/cpulock.py (detection + docstring),
render-slot/cpulock (bypass branch + docstring), kit/test_cpulock.py, and
the worker_build Heavy steps clause. No Blender, film, pins or delivery.
