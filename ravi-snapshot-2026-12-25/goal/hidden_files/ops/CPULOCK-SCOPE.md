# CPULOCK-SCOPE — what render-slot/cpu.lock is for, and who takes it

Job SYS-CPULOCK-WAITS, research, Dec 25 2026 ~15:00–15:10 EST. Read-only; no briefs, skills, kit or lock code edited.

## Revealed problem (14:53–14:58 EST)
- REV-SYS-CONSTRAINT-STRIP-STR-2: a **jobsdb register write** waited ~80 s on cpu.lock behind `assemble_u2_preview.py --partial 800` (U2-PREVIEW-DRYRUN).
- SYS-PREVIEW-ESTIMATE-PASS-2: first probe waited >1 min on cpu.lock; worker then ran light tests at `nice -n 15` **without** the lock.

## Measurements
1. **jobsdb already has its own lock.** `jobsdb.py` takes `fcntl.flock` on `jobs.json.lock` (shared for read, exclusive for update, non-blocking retry, `LOCK_WAIT` 30 s, temp+`os.replace`). Wrapping a register write in cpu.lock adds no safety for the file; it only queues a sub-second write behind whatever CPU job holds cpu.lock. The 80 s wait was pure queue time caused by brief wording ("every CPU-heavy command under flock cpu.lock" read as covering jobsdb calls).
2. **The lock did not protect the render in that window.** Unit 2 frame intervals from PNG mtimes (5-min buckets, EST):
   | window | frames | mean s/frame | max |
   |---|---|---|---|
   | 13:55–14:10 | 170 | 5.2–5.5 | 9.3 |
   | 14:30–14:40 | 92 | 5.9–7.3 | 9.5 |
   | 14:45–14:55 | 81 | 7.3–7.5 | 10.6 |
   | **14:55–15:00** | 24 | **9.43** | 13.1 |
   Live 15:00: Blender 119% CPU on a cell of ~1.5 shared CPUs, `/proc/pressure/cpu some avg60 51%`. Slowdown tracked the number of concurrent workers (5 agents running 14:52–14:58: preview dry run, U3 research, two system reviews, preview-estimate build), most of whose Python/test runs were outside the lock or were the lock holder. cpu.lock serialises only the processes that take it; `nice -n 15` does not stop a 1.5-core cell from losing render time (AGENTS lesson Dec 25 02:37 already says so).
3. **What actually costs the render:** ffmpeg encodes (libx264, already capped `-threads 2` in `kit/encode.py`/`preview.py`), PNG validation sweeps over thousands of frames, large test suites / mutant catalogues (hundreds of cases), Blender. Not costly: jobsdb reads/writes, `cat/grep/sed`, single-file probes under ~2 s.
4. Lock state now: not held (no `/proc/locks` entry on cpu.lock inode 77197).

## Right-way scoping (cited practice)
- A lock protects one named shared resource; hold it for the critical section only, and never take a coarse lock for an operation that already has its own (flock(1) / flock(2) man pages: advisory locks are per-file and only exclude cooperating holders; Python `fcntl.flock` docs; standard "lock granularity" practice — coarse locks serialise unrelated work and create convoys).
- CPU protection of a long render is a **CPU budget**, not a file lock on every command: in render farms this is done with per-job core reservation / slot limits (e.g. Deadline/Flamenco "concurrent tasks" and CPU affinity, Linux cgroup `cpu.max`). Here the equivalent we can actually enforce is: one CPU-heavy process beside the render, under cpu.lock, plus a cap on concurrent agents running heavy work.

Classification:
| command class | cpu.lock? | own lock |
|---|---|---|
| jobsdb read/update | **no** | jobs.json.lock (built in) |
| reads: cat/grep/sed/ls/stat, small json loads | no | none |
| short probes/tests (< ~5 s wall, < few hundred cases) | no, `nice -n 15` | none |
| long test suites, mutant catalogues, PNG sweeps, ffmpeg, any Blender | **yes**, `flock cpu.lock nice -n 15` | — |
| kit/ci.py | never wrapped (self-serialises; deadlock lesson 04:37) | internal |
| writes to shared hand-edited files | file's own `.lock` | per file |

## Exact brief-sentence change (proposal for Ravi; not applied)
Current: "every CPU-heavy command under `flock …/cpu.lock nice -n 15 <cmd>`; flock cpu.lock only for CPU-heavy or writing work, never reads."
Proposed: "While the render runs: ffmpeg, Blender, PNG sweeps, long test suites and mutant catalogues run under `flock …/render-slot/cpu.lock nice -n 15 <cmd>`; jobsdb.py calls, reads and short probes (under ~5 s) never take cpu.lock (jobsdb has its own lock); never wrap kit/ci.py."
(Drops "or writing work": a write's safety comes from the file's own lock, not from the CPU lock.)

## Open point for Ravi (not a brief change)
The 14:55 render slowdown to ~9.4 s/frame came from concurrency, not from lock scope. With 3 video + 2 system agents on a ~1.5-CPU cell, the render rate is the price; the lock rule above removes the queueing waste but does not by itself restore 5.2 s/frame. The render wrangler's contention order (60-frame rate vs mean, >25%) is the existing detector.
