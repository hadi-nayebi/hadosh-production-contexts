# RENDER-QUEUE-TIMEOUT-R report — row 13302, 2026-12-13 08:57 EST

STATS: status done-unreviewed (deadline 08:30 missed, done 08:57); staging landed v1 34453cab20934af24412c11120b4c218ff27ebc8 + v2 673461b098dc3653562bc8c1636778cd6a98a15f (ledger plans/jobs/ledger/stage-20261213-084833.json); probe exit 0, 32.3s wall (<90), busy=True queue_depth=1, queue-timeout 3s cold fallback, work/13302/probe.mp4 4355B; harness HARNESS_OK (4 protocol cases); B063 still work/13302/b063_424.8_390px.png 390x219 55720B visually checked; 3266 still already work/12404/b065_439.5_390px.png. gaps_closed=0 json_writes=0 plan_ready=no. maturity: raw only.

CLAIMS:
- system/capture/review.py server: accept-thread per client replies {queued,busy,queue_depth} immediately, queues job, renders only on main thread (Playwright greenlet cannot switch threads; v1 threaded render failed real test long_exit=1, fixed v2); listen backlog 4->16.
- Client: --queue-timeout S / MUSE_REVIEW_QUEUE_TIMEOUT, default 15, -1 wait forever, 0 cold if busy; timeout covers queueing only until 'started' (or first log from old server); on timeout closes socket (server skips job) and renders cold to unique .cold output; busy depth>=3 goes cold at once; png kind dispatched cold too.
- Enqueued only via plans/context/stage_writer.py --base-from pristine (v1) / pristine2 (v2); root sha256 fbdf54cd != base 68011c01 != original 69c0f6c6; no direct GitHub calls.
- Probe deviation named in row 13302: probe client direct (fast lock held by long job, heavy queue clogged by blender over-holds tickets 415-419, heavy ticket waited 550s); tiny live-latency-test scene because full-scene load exceeded 120s fast hold twice under load 11-27.
- Owed: live/main warm server restart to pick up new review.py (main was replaced mid-job by another lane's tools/review_serve.py, not touched); 12254 re-review citing B063 still path.
