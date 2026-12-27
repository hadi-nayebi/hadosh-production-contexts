# REV-SYS-CPULOCK-NO-RENDER-NO-QUEUE — verdict: right way

No must-fix. Critical list covered on the real product (live wrapper +
kit/cpulock.py, diff vs builder pre/ confined to kit/cpulock.py,
render-slot/cpulock, kit/test_cpulock.py, worker_build Heavy steps clause):

- No render = no queue: probe re-run 10 passed, 0 failed (probe-rerun.log)
  — step beside sibling holder rc 0 in <1 s, siblings overlap; live check
  render_processes() == [] and queue_needed() False with Blender free.
- Render running = priority queue unchanged: planted blender-named sleeper
  with -a queues (rc 125 at -w bound), critical beats queued normals
  (order C,n,n); pre-existing priority/timeout/wrapper cases all pass
  forced-queue hermetic in kit/test_cpulock.py re-run: 67 passed, 0 failed
  (test-rerun.log). Library acquire() untouched/always queues; consumer
  kit/test_ci_render_detect.py re-run 81 passed, 0 failed
  (consumer-rerun.log).
- Identity never a substring: shell/flock naming blender -a, notblender,
  blender.py, flag after --, dump session (no render flags) all not
  renders (test identity plants + probe). My plant: argv0 spoof
  (exe=/bin/bash, argv0 blender -a) -> [] (plants.log). Real binary is
  tools/blender-4.3.2/blender, exe basename "blender"; argv0 fallback only
  where exe unreadable.
- Forcing values refused by name: yes/empty/2/true in builder tests;
  my plants ' 1', '01', 'TRUE', '-1' all ValueError naming
  SZ_CPULOCK_RENDER, wrapper rc 2 runs nothing (plants.log). No-queue
  exit passthrough rc 7; unknown --job still refused rc 2 before queueing.
- Census: builder census.py re-run diff-empty vs census.log
  (census-rerun.log): library acquire calls 2 (kit/ci.py serial, render
  running only), raw flock cpu.lock in cron bodies 2 named (needs Hadi's
  yes to edit, already in worker_ops), register overrun causes naming
  cpulock/queue 39. worker_build Heavy steps clause carries the
  no-render rule in the same job.
- Nothing in front of Blender/delivery: wrapper only stops queueing when
  no render exists; named boundaries (render admitted mid-step, --python
  render with no flags, raw flock callers) accepted on builder evidence.

Unseen-spelling census (census.log): claimed enumeration = render flags
-a/--render-anim/-f/--render-frame/--render-frame= before --, exe basename
exactly blender (identical to blender_detect.blender_activity). Live
launchers emit separate tokens only (draft_core.py '-f'/'-a',
chunk_stills.py '-f', render_chunk.sh); combined/attached forms
count_outside 0. My unseen plants -ba, -f12, -f+1, --render-anim=1 are
not detected (plants.log) — archive, dropped: no live launcher produces
them and both detectors share the one enumeration, so a launcher emitting
them changes both together; no consumer decision changes today.
