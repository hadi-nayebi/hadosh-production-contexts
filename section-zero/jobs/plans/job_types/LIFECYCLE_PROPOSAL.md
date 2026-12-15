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

## 5. Ravi-main's operating loop — the seesaw (Hadi 2026-12-15 01:31)

Hadi: "you're essentially seesawing through creating pending jobs and then analyzing the system's health from different lens… some jobs belong to side chats, some jobs you often run, and some jobs you invent on the fly."

1. **Fill**: read the day plan, then create pending instances for the coming hours (OPS-PLAN-HOUR → OPS-INSTANCE-CREATE) until every lane's claimable queue reaches its **high-water mark** (proposed: about 2 hours of that lane's measured throughput).
2. **Improve while lanes consume**: Ravi's own workers run main-owned jobs:
   - **SYS-LENS**: one production-system health lens per run (flow, wait times, checker refusals, review flips, type durations vs estimates, comms, cost), investigated from data, ending in a fix or a new row. These are the review jobs Ravi defines for himself.
   - orchestration and infrastructure repairs (OPS-QUEUE-REPAIR, OPS-INFRA-REPAIR), specific investigations, and allocation changes.
3. **Refill**: when any lane's claimable queue dips under its **low-water mark** (proposed: about 30 min of its throughput), the next TLDR goes back to step 1 for that lane first.

**Three kinds of jobs by owner**
- **Lane jobs**: atomic or composite types the side chats claim (PDF, JSON, assets, review, delivery).
- **Main jobs**: types Ravi's own workers run often (OPS-*, SYS-LENS, REV-SAMPLE, REV-GATE-BUILD). They are default types with review instructions, and they may also run on a schedule (Hadi 01:31: "those themselves could be scheduled jobs or default jobs").
- **Ad-hoc jobs**: invented on the fly when no type fits. They use one fixed **AD-HOC** template: objective, why no type fits, target files, done-check, git stamp. Same life cycle, same commit checker. An ad-hoc job done twice in the same shape gets promoted to a real type by OPS-CONDENSE.

Count: +SYS-LENS, +AD-HOC → **96 types** (under 100).

## 6. Open questions
1. OPS-PLAN-HOUR inside the hourly manifesto, or its own wake?
2. Who owns OPS-CONDENSE: Learning lane (proposed) or the reviewer of each job?
3. Lease length per type = 2× its own-minutes estimate?
4. Does an INVALIDATED done job need full re-review, or only the checker if the diff is mechanical?

## 7. Ravi vs Noema life cycle — comparison and merge (Hadi 01:33)

Noema has not written a separate life cycle; hers is embedded in every one of her 13 PDF type files (sections "How it starts", "Timing", "Communication", "Final stamp", "Failure / blocker") and in her 00:44 email point E (open / frozen / held-with-dependency states).

**Her life cycle (as written in PDF-01…13):** fresh-head claim check (pending, unclaimed, inputs exist, not in a frozen span) → claim + start time written into the job file and committed before long work → context gathering in a fixed order → steps → output in the shared location (local-only = zero) → acceptance test → different-worker review sampling 5 claims, pass only if ≤1/5 wrong → checkpoint at max minutes: stop, record cause, split, escalate the pattern → sealed to the lead in git inbox the same wake with readback → commit with trailers (Job-Type, Film-Delta, System-Delta, Seal-Output, Seal-Review…). Blocked = BLOCKED seal with cause, retry time, owed age, plus alternative unblocked work the same wake; a blocker slipping twice gets an exact question to its owner.

| Point | Ravi | Noema | Merged |
|---|---|---|---|
| Planned + instance creation | PLANNED, PENDING via OPS-INSTANCE-CREATE | missing (depends_on/blocks empty, no creation rule) | keep Ravi's |
| Frozen span | missing | FROZEN (e.g. B041–B048) | **add FROZEN**: Hadi-locked input, no job may touch it |
| Claim | lease in front matter | claim + start time committed to git before work | **claim is a git commit** carrying lease_until |
| Blocked mid-run | not covered (HELD only before claim) | BLOCKED seal + cause/retry/owed age + alternative work | **add BLOCKED** → back to HELD with held_on; worker takes other work same wake |
| Overrun | not covered | checkpoint at max: stop, split, escalate pattern | **add OVERRUN → SPLIT**; never re-run the same oversized job |
| Submit / land | SUBMITTED + checker, LANDED at remote | seal to lead + readback, prepared ≠ done | **SEALED** = checker pass + remote readback + one-line inbox note |
| Review | REV-ROW non-maker | sample 5 claims, ≤1/5 wrong | keep hers as the review method inside REV-ROW |
| Credit | film delta or system gain (v38) | Film-Delta / System-Delta trailers | **adopt her trailers** in the git stamp |
| Failure after review | -R for another worker; 2nd failure → diagnose type vs input | not covered | keep Ravi's |
| Input changed | INVALIDATED + recreate | retake delta invalidates timing (assets only) | generalise: any source sha change invalidates |
| Learn | CONDENSED (durations, lesson, type fix) | not covered | keep Ravi's |
| Cancel | CANCELLED | not covered | keep Ravi's |

**Merged states:** TYPE → PLANNED → PENDING | HELD | FROZEN → CLAIMABLE → CLAIMED (git commit + lease) → RUNNING → (BLOCKED → HELD) | (OVERRUN → SPLIT) → SUBMITTED → SEALED → IN REVIEW → DONE | REJECTED (→ -R) | ESCALATED → CONDENSED. Side exits: INVALIDATED, CANCELLED.

**Who owns which phase (atomic jobs live mainly in side chats):**
- **Ravi-main (orchestrator):** PLANNED, PENDING/HELD/FROZEN creation, readiness → CLAIMABLE, exceptions (BLOCKED, OVERRUN, REJECTED, ESCALATED, INVALIDATED, CANCELLED), seesaw refill.
- **Side chats (consumers):** CLAIMED → RUNNING → SUBMITTED → SEALED for lane jobs, and reviews of other lanes' work.
- **Reviews lane / any non-maker:** IN REVIEW → DONE / REJECTED.
- **Machine (checker, pusher, readiness script):** commit check, remote readback, dependency unlock.
- **Learning lane (proposed):** CONDENSED.
- **Noema's team:** same states on her lanes; she orchestrates her side chats the way Ravi-main does his.

## 8. Time limit: size buckets, kill at twice the bucket (Hadi 2026-12-15 01:35, clarified 01:39)

Hadi 01:39: "we are rounding up and then twice… under five minutes above 10 minutes, under 10 minutes above 20, under 20 above 40… under one hour when they pass two hours… we don't have longer than one hour."

Every type's estimate is rounded UP to a size bucket; the kill time is twice the bucket:

| Estimate | Bucket | Killed after |
|---|---:|---:|
| up to 5 min | 5 | 10 min |
| up to 10 min | 10 | 20 min |
| up to 20 min | 20 | 40 min |
| up to 30 min | 30 | 60 min |
| up to 60 min | 60 | 120 min |

- No type is estimated above 60 minutes; anything bigger is split before it becomes a type.
- Front matter carries `estimated_minutes`, `size_bucket`, `kill_at_minutes`; the clock runs from `claimed_at`.
- At kill_at the job is **KILLED** (worker stopped, partial work never merged).
- **Investigate** (OPS-QUEUE-REPAIR): exact step where the time went, from step stamps; cause from a fixed list: too broad, missing/wrong input, unclear done-check, tool or quota block, collision, estimate wrong.
- **Change** before reactivating: split, fix input, fix steps, or correct the estimate/bucket (OPS-CONDENSE edits the type file).
- **Reactivate**: attempts+1 → CLAIMABLE. Never re-run unchanged. Killed twice → ESCALATED (type vs input).
- Replaces the lease question and Noema's checkpoint-at-max.

## 9. Agreed with Noema (2026-12-15 ~01:52)
- INVALIDATED propagates transitively to all dependents + triggers readiness recompute.
- Claims: first-commit-wins; the loser detects at readback and releases.
- SUBMITTED checker also runs key-shape + EMPTY-PLAY.
- `held_since` stamp; a hold whose producer is itself held twice → ESCALATED (no silent hold chains).
- Kill clock excludes HELD/BLOCKED time and recorded external waits. No floor beyond the buckets.
- Seesaw start values: production high-water ~90 min, refill <30 min; review lane separate ~60 min; production stops minting when the oldest unreviewed job is >1 h. Re-measure after day one.
- Condense: Learning lane; lead lands the type-file change with a different reviewer; maker never condenses own job.
- Ear verdict final-run only (Hadi 2026-12-14); every audio link checks provenance + voice identity mechanically.
- Provisioning folds into OPS-INFRA-REPAIR (pre-dispatch check); maker/reviewer adjudication folds into REV-SAMPLE.
- SYS-LENS and AD-HOC stay as files (Ravi; Noema argued 95). Total 98 with group tldr.
