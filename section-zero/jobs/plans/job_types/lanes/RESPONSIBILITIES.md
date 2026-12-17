# Who does what around a job (Hadi 2026-12-15 23:06 / 23:26)

Three layers, the same on Ravi's and Noema's side. Each layer does only what needs its context.

| Layer | Who | Owns | Never does |
|---|---|---|---|
| Lead | Ravi-main / Noema-main | plan; mint pending instances (copy of the type + objective + front matter, `priority` set at mint); cross-lead review = the star gate; stars + ledger; owner fixes to types; inbox notes to the other lead; Hadi | execute lane jobs |
| Side-chat agent | Context, Teamwork, Reviews, Learning | answers every wakeup report (OPS-LANE-RESPOND): verify against git, first review of the output, decide accept / blocked / rerun; **manages the flow**: a failed review → `jobs.py review <id> <agent> reject <evidence>` mints `<id>-R` (copy with updated front matter, cause, `not_by` the failed worker) back to CLAIMABLE; a KILLED/dead/stale worker run → diagnose the step from the session log, `jobs.py reactivate <id> "<what changed>"` (never unchanged), second kill → escalate to lead; **communicates**: team end-of-run post + HQ pointer (`context/hq_append.py append`, into `hq/HQ.json`) to the lead | mint new work, edit types, write lead inbox notes, record stars, message Hadi |
| Worker | the side chat's wakeup job (OPS-LANE-WAKEUP, renamed from OPS-LANE-TLDR) | pick from the script's filtered list (`lane_wake.py` → `jobs.next_for`: CLAIMABLE · this chat's roles · optional tags · scope not busy · sorted priority → deadline → estimate), execute exactly per type, seal, commit, TLDR + session log with never-empty `actions:` | post to team/HQ/inbox, review its own run, decide reruns or routing |

Every done job pairs automatically with a review: worker wakeup report → side-chat review/decision → lead cross-review.
The two wakeup types run alongside every job, so they collect stars faster than any single job. When they reach five stars they graduate but keep running; each later unit still reviews their sessions, and a run-exposed problem reopens them as a fix under the no-star-loops rule.
Ready for use = both leads, each on their own side, complete the whole loop (mint → pick → run → wakeup report → response → cross-review) several times without a hand step.
Any step a layer finds itself doing that belongs to another layer is logged `SKIP`/`DECIDE` and becomes a problem line on the instruction that put it there.

## Timing and concurrency (Hadi 2026-12-16 03:48 + 03:57: pace matches job length; anticipate errors, prevent them)

How the Muse scheduler runs a lane (verified from run records 2026-12-16):
- Each lane is one cron, every 3 minutes: Context and Production (start ~:50:12), TestB in the Reviews chat (start ~:52:40, offset ~1.5 min).
- A run is never killed by the next tick. Each run has a 20-minute budget (timeout_secs 1200).
- One cron never runs two copies at once. A tick that lands mid-run waits and starts right after the run ends (Context 0353 started 22 s after 0350 finished). Missed ticks collapse to one, so a 5-minute job simply means the next wake runs back to back, with no pile-up.
- Our own kill is the engine's, not the scheduler's: kill_at = claimed_at + 2 × size bucket (5-min estimate → killed at 10 min, 10 → 20). A killed instance is diagnosed and reactivated with a change, never rerun unchanged.
- Different crons run in parallel, so two or three lanes can wake in the same second. That is where races live; the three protections below cover them.

Protections, each with a planted test:
1. Atomic claim: `jobs.claim` takes an O_EXCL lock file `<instance>.md.claimlock` around its read-check-write (stale after 120 s = dead claimer). Four concurrent claims on one instance → exactly one wins (`jobs.py selftest`). Instance writes are atomic (temp file + rename), so no reader sees half a file.
2. Sync never reverts a live claim: `branchsync.reconcile` resolves a conflicting `job_instances/*.md` by lifecycle, never with the append-log `--union` merge (which at 03:21:51 interleaved two front matters and reset Context 0320's claim to CLAIMABLE). Further-along state wins; at the same stage a local CLAIMED/RUNNING/SUBMITTED file wins; otherwise the file is skipped and logged, untouched (`branchsync.py --selftest-instances`).
3. Speed is measured, not assumed: `core/jobs/lane_speed.py` prints per lane per hour wakes, picks, picked-none share and worker minutes, plus the median wait for a lane (CLAIMABLE→CLAIMED) and for cross-review (SUBMITTED→DONE/REJECTED), before vs after the 3-minute lanes. A high picked-none share means lanes are starved: the fix is minting, not cadence.
