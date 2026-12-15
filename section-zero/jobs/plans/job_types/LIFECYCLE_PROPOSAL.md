# Job lifecycle + orchestration — PROPOSAL (Ravi, 2026-12-15 01:35 EST)

Status: PROPOSAL for Hadi + Noema. Hadi 01:29: think through the whole life cycle of a job (planned → created → claimed → executed → verified → condensed, with failure paths), who runs each step, and how TLDRs change once a daily plan exists. Types stay video-agnostic; only instances carry Section Zero inputs.

## 1. Life cycle of one job (states live in instance front matter `status:`)

| # | State | Entered by | Exit check |
|---|---|---|---|
| 0 | TYPE | fixed file in plans/job_types/<group>/ | — (never edited by an instance) |
| 1 | PLANNED | OPS-PLAN-DAY / OPS-PLAN-HOUR puts type + objective + lane in the plan | appears in the plan block |
| 2 | PENDING or HELD | OPS-INSTANCE-CREATE copies the type, fills source (+sha), unit/segment/beat, target_files/paths, depends_on, lane, deadline, instantiated done-check | no empty source/target/check; HELD names `held_on: <exact input>` |
| 3 | CLAIMABLE | readiness recompute (inside OPS-INSTANCE-CREATE) when every depends_on is done | appears in `lane_queue <lane>` |
| 4 | CLAIMED | a lane worker; stamps claimed_by, claimed_at, lease_until | lease not expired |
| 5 | RUNNING | worker: Start → Context gathering (files, research, skills named in the type) → Steps | heartbeat inside lease |
| 6 | SUBMITTED | worker's final git commit with the stamp | commit checker: listed files touched, nothing else, JSON paths inside target_paths |
| 7 | IN REVIEW | REV-ROW by a non-maker, from fresh files | verdict effective yes/no with evidence |
| 8 | DONE | review yes; done_at stamped, own minutes computed | — |
| 9 | LANDED | seal step / LIVE-PROMOTE / shared-pack copy proves it at the remote head | receiver-side proof, not "queued" |
| 10 | CONDENSED | OPS-CONDENSE: duration into the type's measured stats, lesson (if any) into LESSONS, type file amended if the run exposed a gap | closed |

## 2. Failure paths (never edit history; a redo is a new instance linked to the old)

- **Checker refuses the commit (6)** → back to RUNNING, same worker, once; second refusal → FAILED, cause logged.
- **Lease expires / worker died (4–5)** → OPS-QUEUE-REPAIR releases to CLAIMABLE, attempts+1, one-line cause.
- **Review says no (7)** → original closes as REJECTED; OPS-QUEUE-REPAIR creates `<id>-R` copying inputs + the reviewer's cause; goes to a different worker.
- **Second failure on the same instance** → ESCALATED: diagnose whether the TYPE is wrong (→ OPS-CONDENSE amends the type file) or the INPUT is wrong (→ job on the upstream type). Never a third blind retry.
- **Upstream input changed** (transcript amended, PDF re-approved, audio retake) → every instance whose source sha no longer matches becomes INVALIDATED and is recreated by OPS-INSTANCE-CREATE; DONE work downstream is re-checked, not silently kept.
- **Plan changed / no longer needed** → CANCELLED with reason (counts as nothing, not as failure).

## 3. Who runs which step (Team operations, revised)

| Lifecycle step | Type | Runs |
|---|---|---|
| daily plan (from measured durations + where we are) | OPS-PLAN-DAY | Ravi + Noema, daily, Hadi's yes for changes in shape |
| **hourly plan ahead** (Hadi 01:29): pick next hour's types/objectives/lanes from the day plan | **OPS-PLAN-HOUR** (replaces OPS-PLAN-BLOCK) | Ravi-main, hourly |
| create pending instances + readiness recompute | OPS-INSTANCE-CREATE (absorbs JSON READINESS-RECOMPUTE) | Ravi-main / on events |
| fill free slots | OPS-DISPATCH | dispatcher |
| leases, releases, redos, invalidations, escalations | OPS-QUEUE-REPAIR | dispatcher / Ravi-main TLDR |
| review | REV-ROW (+ REV-SAMPLE) | Reviews lane / any non-maker |
| landing proof | seal step / LIVE-PROMOTE | the maker / delivery |
| **condense**: durations, lessons, type-file amendments | **OPS-CONDENSE** (new; answers "type maintenance as its own job": yes) | Learning lane |
| report | OPS-TLDR, OPS-MANIFESTO | Ravi-main + each lane |
| comms, liaison, self-maint, infra | OPS-COMMS, OPS-LIAISON-SWEEP, OPS-SELF-MAINT, OPS-INFRA-REPAIR | as today |

Count change: Ops 11 → 12 (+OPS-CONDENSE, PLAN-BLOCK renamed PLAN-HOUR), JSON 27 → 26 (READINESS-RECOMPUTE merged into OPS-INSTANCE-CREATE). **Total stays 94.**

## 4. How TLDRs change once the plan exists

**Ravi-main TLDR (every 15 min) = orchestrator wake, not a report job:**
1. Read today's plan + this hour's block.
2. Plan vs actual from instance stamps: what was planned, created, claimed, done, landed; slips and their cause.
3. Act on lifecycle exceptions: escalated, invalidated, expired leases, rejected-without-redo, held rows whose input landed.
4. Create/adjust next instances (OPS-INSTANCE-CREATE) so every lane has its next work claimable.
5. Report: plan progress first, then exceptions handled, then the response line.
The hourly slot (manifesto) runs OPS-PLAN-HOUR for the next hour + the time-of-day check.

**Side-chat TLDRs = lane consumers:**
1. Read its lane's claimable queue from the plan.
2. Claim → execute → submit; review other lanes' work when assigned.
3. Report its lane's lifecycle numbers: claimed, submitted, refused by checker, reviewed yes/no, own minutes vs type estimate.
Their instructions are rewritten from this design after Hadi's yes (not before).

## 5. Open questions
1. OPS-PLAN-HOUR inside the hourly manifesto, or its own wake?
2. Who owns OPS-CONDENSE: Learning lane (proposed) or the reviewer of each job?
3. Lease length per type = 2× its own-minutes estimate?
4. Does an INVALIDATED done job need full re-review, or only the checker if the diff is mechanical?
