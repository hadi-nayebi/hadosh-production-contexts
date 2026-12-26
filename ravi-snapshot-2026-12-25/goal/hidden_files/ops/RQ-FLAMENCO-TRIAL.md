# RQ-FLAMENCO-TRIAL — report (Dec 25, 2026, 05:23–05:30 EST)

## Verdict
**Flamenco not adopted — trial could not run: the install is blocked from this VM.**
Per the task rule ("installs that look like more than 25 min: stop, write what you
found"), I stopped and specified the FIFO fallback below. No adoption without Ravi.
Decision function: unmeasured overhead/memory reads **reject-unmeasured**, never adopt.

## What was measured / attempted (evidence)
- Baseline (reference, already on disk): plain CLI, `unit2-build/bench/bench.json`,
  Picture-02-FIX1.blend, 2 threads, nice 5 — f9 12.97 s, f783 10.55 s, f1690 10.94 s,
  f1485 9.63 s (mean 11.02 s/frame). Preset mismatch: none.
- Flamenco latest stable is **3.9.3**; one archive holds Manager+Worker
  (`flamenco-3.9.3-linux-amd64.tar.gz`, flamenco.blender.org/download/, checked Dec 25).
- Download from this VM: **403 Forbidden / "Your request was blocked."** for
  flamenco.blender.org/downloads/* (3.5/3.6/3.7/3.9.3 tried, with and without a
  browser user-agent), projects.blender.org (source + releases), and
  download.blender.org. The proxy blocks *.blender.org; github.com answers 200 but
  there is no blender/flamenco repo there (auth prompt = not found), and Blender
  mirrors (nluug, ocf.berkeley, clarkson) carry only demo/release/source — no
  flamenco directory (404). No Go toolchain on the VM, so building from source is
  also out (and its source host is the same blocked domain).
- So: Manager+Worker overhead and memory are **unmeasured**. The claim_proof
  enumeration over frames × {CLI, Flamenco} cannot run without the binary; the
  decision-function half was run: boundary cases 4.9/5.0/5.1 % × 299/300/301 MB
  plus unmeasured inputs all correct, exhaustive sweep (overhead 0–10 % in 0.1
  steps × memory 0–600 MB) confirms adopt ⟺ overhead <5 % AND memory <300 MB.
  Script: /tmp/flamenco-trial/decision_test.py (ephemeral; logic reproduced above).
- Blender slot: never taken (no Blender run in this trial), so nothing to release.

## Options for Ravi
1. **FIFO session queue (specified below)** — buildable today, no install, covers
   scripted sessions (build/dump/gate) that Flamenco does not model anyway
   (scorecard §4). Estimated build: one atomic job, ~15 min + review.
2. Retry Flamenco if Hadi drops `flamenco-3.9.3-linux-amd64.tar.gz` (~30 MB class)
   into Drive/workspace: then this same trial is ~15 min (Manager+Worker on
   localhost, submit the 4 bench frames, sample /proc). Worth it only if a second
   machine ever joins; on one 1.5-core VM the queue is the gain, not speed.

## FIFO session queue — specification (~60 lines, one runner)
Amended Dec 25, 2026 05:33 EST by RQ-FLAMENCO-TRIAL-2 per REV-RQ-FLAMENCO-TRIAL
(four defects: fixed timeout, no CI gate, inferred crash state, any-worker argv).
Purpose: replace hand admission (`flock -w 60` by Ravi) with an ordered queue:
Ravi admits sessions in the written order, one runner executes them in that
order, status visible in files. Keeps the existing `blender.lock` as the mutex
so nothing else changes.

- Layout: `render-slot/queue/` — one JSON file per admitted session, named
  `<seq>-<job>.json` (seq = zero-padded counter under a short flock, assigned
  at admission so queue order IS Ravi's written order), containing only
  `{job, band, admitted_at, admitted_by}`; `queue/done/` receives it with
  `{started_at, finished_at, rc}` added; `queue/orphaned/` receives started
  sessions whose runner died (below). Status = `ls queue/`.
- Enqueue is Ravi's admission act, never a worker self-queue (worker_ops,
  Dec 24 23:35): only Ravi (or a job carrying his written order naming the
  job id) writes an entry, and the entry carries no argv. The runner resolves
  argv/cwd/log/timeout/idempotent from the register job's `session` field and
  refuses to start a job that is missing from the register, not
  `waiting_blender_admission`, or whose dependencies are not done — free-form
  JSON dropped in the folder can start nothing.
- Priority bands, set by Ravi at admission: 0xxxx render, 1xxxx gate/build,
  2xxxx research; FIFO inside a band.
- Per-session timeout from the register (`session.timeout_s`), never a fixed
  cap: renders carry `null` (no kill — a Unit 2 render is ~8 h at bench rate
  and a 1500 s timeout would kill it at 25 min) or a bound Ravi sets from the
  job estimate; scripted build/dump/gate sessions default to 1500 s. The
  runner kills only when `timeout_s` is set and exceeded, and records rc.
- Admission gate inside the runner, before every start: acquire
  `blender.lock`, then run `python3 kit/ci.py --require` (no outer cpu.lock —
  ci.py serializes its own checks; wrapping it deadlocks, Dec 25 04:52). If it
  refuses (kit code changed after the CI pass, as at the 04:57 dump refusal),
  the runner releases the lock, writes a `.blocked-ci` marker, starts nothing,
  and leaves the queue order intact — a stale kit blocks the head, it does not
  let later sessions jump it. The wrangler/dashboard surface the marker; Ravi
  reruns CI and admission proceeds.
- Explicit started state + heartbeat, no blind rerun: before exec the runner
  atomically writes `<seq>-<job>.started.json` `{pid, started_at, boot_id}`
  (boot_id from /proc/sys/kernel/random/boot_id) and touches a heartbeat file
  every 30 s while the child lives. On runner restart: no started marker =
  never ran, safe to start; started marker + same boot_id + pid alive = adopt
  and wait; started marker + boot changed or pid dead = move entry to
  `queue/orphaned/` with a `.failed` marker and do NOT rerun — Ravi decides
  requeue by hand (placeholder-PNG deletion first for renders). Only a
  session whose register field says `idempotent: true` (regenerating
  build/dump) may auto-requeue, once, with the count in its marker.
- Runner (one process, ~45 lines): takes `queue/runner.lock` non-blocking
  (second runner exits); loop { pick lowest seq; if none, sleep 5 s (bounded
  poll of a directory, not a wait-loop on a gate); gate + lock as above; run
  register argv, stdout to the session log; on exit move JSON to done/ with
  rc and times; on rc≠0 leave a `.failed` marker so wrangler/dashboard see it
  without parsing logs }.
- Dashboard/wrangler read: queue depth + oldest wait from filenames/mtimes,
  `.blocked-ci`/`.failed`/orphaned markers, heartbeat age — slot-idle with a
  non-empty queue, a CI-blocked head, and an orphaned session are each
  mechanically detectable.
- Out of scope: priorities beyond bands, preemption, multi-machine, web UI.
  That is exactly the Flamenco feature set we do not need on one VM.

## Lesson candidate (for worker_ops)
A trial whose install depends on one vendor domain should check reachability of
that domain before the slot is reserved: *.blender.org is proxy-blocked from this
VM (403), discovered only at trial time. Preflight: `curl -sI` the exact artifact
URL in the job's claim_proof reference step.
