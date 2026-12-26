# REV-RQ-FLAMENCO-TRIAL — review (Dec 25, 2026, 05:28–05:30 EST)

Verdict: **RQ-FLAMENCO-TRIAL = shortcut** (narrow: the trial verdict is right;
the FIFO specification it hands over is not buildable as written).

## What holds
- Install block is real. Re-probed live 05:29 EST: `flamenco-3.9.3-linux-amd64.tar.gz`
  on flamenco.blender.org and download.blender.org both return 403 through this
  VM's proxy; no Go toolchain. Stopping per the >25-min install rule was right.
- Reject-unmeasured is the right verdict: adoption requires measured overhead
  <5% AND memory <300 MB (scorecard §4); unmeasured cannot adopt. Fail-closed.
- Decision function sound at boundaries: independently probed 4.9/5.0/5.1% ×
  299/300/301 MB, None inputs, and a 0–10% × 0–600 MB sweep — adopt ⟺
  overhead <5 AND memory <300, 0 mismatches.
- Baseline bench.json figures quoted correctly (mean 11.02 s/frame).
- Single-machine Flamenco is professional (Manager can be a Worker machine —
  Flamenco Quickstart, flamenco.blender.org/usage/quickstart/) but buys only a
  queue here, and does not model scripted build/dump/gate sessions (scorecard §4).
  A small FIFO queue is the right fallback shape at 1.5 cores.

## Why shortcut: the FIFO spec breaks slot rules
1. **Fixed `timeout 1500` with a render priority band.** Unit renders run hours
   (Unit 2 ≈8 h at bench rate); a queued render would be killed at 25 min.
   Timeout must be a per-session field, none/short only for scripted sessions.
2. **No admission gate.** Current admission refuses a session when kit code
   changed after the CI pass (04:57 EST dump refusal). The runner auto-starts
   whatever is queued, bypassing `kit/ci.py --require` freshness.
3. **Crash state is inferred, not explicit.** No started-marker/heartbeat:
   on runner restart the lowest seq reruns blindly, while the spec also says a
   started session is "requeued once by hand" — the restart wins the race.
   Professional managers gate requeue on explicit job state + lost heartbeat
   (own lesson, REV-RENDER-RECOVER). Non-idempotent sessions must not auto-rerun.
4. **Any worker enqueues arbitrary argv.** Slot rule: Ravi admits every session
   in the written order; no worker self-queues (worker_ops, Dec 24 23:35).
   Enqueue must be Ravi's admission act (or carry his order), and argv should
   come from the register job, not free-form JSON any process can drop in.

Redo registered: RQ-FLAMENCO-TRIAL-2 (amend spec only; no trial rerun, no build).
Lesson added to worker_ops (preflight candidate + queue-spec rules).
