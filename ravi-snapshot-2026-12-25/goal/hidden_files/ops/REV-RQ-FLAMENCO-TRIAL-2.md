# REV-RQ-FLAMENCO-TRIAL-2 — review (Dec 25, 2026, 05:33–05:35 EST)

Verdict: **RQ-FLAMENCO-TRIAL-2 = shortcut** (narrow: the four named defects are
addressed in the text; the amended spec still is not buildable as written
against the live register and its own loop).

## What holds (the four defects)
1. **Timeout:** per-session `timeout_s`; renders `null` or a Ravi bound from the
   estimate, scripted sessions default 1500 s. No fixed cap kills a render.
2. **CI gate:** runner acquires `blender.lock`, runs `kit/ci.py --require`
   with no outer cpu.lock (04:52 deadlock lesson), refusal writes
   `.blocked-ci`, starts nothing, queue order intact — head blocks, later
   sessions do not jump it. Matches the 04:57 freshness refusal.
3. **Crash state:** explicit `<seq>-<job>.started.json` {pid, started_at,
   boot_id} before exec + 30 s heartbeat; restart adopts same-boot live pid,
   orphans boot-changed/dead-pid entries with `.failed`, never auto-reruns;
   Ravi requeues by hand (placeholder-PNG deletion first); only register
   `idempotent: true` may auto-requeue, once, count in marker.
4. **Enqueue:** Ravi's admission act, entry carries no argv, runner resolves
   argv/cwd/log/timeout from the register and refuses missing / not
   `waiting_blender_admission` / deps-not-done jobs.

## Why shortcut
1. **Register field collision (live data).** The spec resolves argv/timeout
   from "the register job's `session` field", but `session` already exists in
   jobs.json with a different meaning: `U2-VERIFY-COMP-LINKS.session` is the
   string `"U2-GEN-BUILD"` (the admitted session it rides inside). A runner
   built to spec reads `session.timeout_s` off a string, and writing the new
   dict would destroy the existing meaning. The spec names no new field and
   no jobsdb validation for it (argv list shape, timeout null-or-positive,
   idempotent bool). Professional practice: check the live schema before
   naming a field (own lesson, REV-ROLES: review against live data shapes).
2. **Blocked/refused head spins.** The runner loop sleeps 5 s only when the
   queue is empty. On CI refusal it releases the lock and loops: pick same
   head, re-acquire, re-run `ci.py --require`, rewrite marker — unbounded,
   on a 1.5-core VM, competing with the CI rerun that would unblock it.
   Same for a head refused for deps/status: behaviour unspecified (block?
   skip? spin?). A queue spec states its poll/backoff on every non-start
   path; only the empty path has one. (Own rule: never a wait-loop without
   a max wait / bounded poll.)
3. **Adopt-by-pid is not identity.** Same boot + pid alive can be a reused
   pid after the child died; the runner then waits on an unrelated process
   while the heartbeat (touched by the dead runner) is stale — and the
   restart rule never consults heartbeat age. Record process start-time
   (/proc/<pid> stat field 22) in the started marker and require it to
   match; stale heartbeat + mismatched identity = orphan.
4. **Trust claim overreaches.** "Free-form JSON dropped in the folder can
   start nothing" is false as written: any same-UID worker can drop
   `{job: <waiting job>, band, admitted_by: "Ravi"}` with a low seq and the
   runner starts it — argv is register-bound (good), admission identity is
   procedural, not enforced. State the trust boundary honestly instead of
   claiming enforcement the filesystem cannot give.

Redo registered: RQ-FLAMENCO-TRIAL-3 (amend spec only): rename the register
field (e.g. `blender_session`) + jobsdb validation shape; bounded poll
(e.g. 30 s) on CI-blocked and refused-head paths with head-blocking stated;
started marker carries pid + process start-time, restart checks both and
heartbeat age; honest trust-boundary wording. Lesson added to worker_ops.
