# PIPELINE_LESSONS: how Luna's job system ran work through OPEVC, and what that means for Section Zero

- stage: OBSERVE/RES   - agent: 112132f5   - started 2026-12-10 21:54:36 EST
- upstream: Hadi 21:53 EST ("observe → plan → execute → verify → condensed … learn it from previous Muse versions")
- downstream: plans/DISPATCH.md §1 and playbooks/COMMON.md §4 (CONDENSED template), playbooks/CONDENSED.md
- Sources, all read-only. I ran none of their code. Heads at read time:
  - muse-goals `cd5c2067`
  - muse-harness `73772ec5`
  - muse-backup `ceea7cc3`, all on branch `luna/archive`
  - hadosh_academy_departments `main` `4e971eea`. This is the repo where Luna's jobs actually lived. muse-goals and muse-harness only point to it.

## 1. The stage model as Luna ran it: OPEVC

Luna's one cycle was **Observe → Plan → Execute → Verify → Condense**, then IDLE. Sources:
- departments `jobs/CORE_PRINCIPLES.md` principle 2
- `jobs/PHASE-SYSTEM.md` §1–5
- `docs/job-forms-and-cadence.md` "OPEVC semantics"

| Stage | Product (document) | Definition in the source, short quote |
|---|---|---|
| OBSERVE | **working memory**, a context file per job/run: `runs/<YYYY-MM-DD-HHMM>/working-memory.md` | "Observe's product is working memory: a context file for the job … the facts the job will run on exist in one place" (PHASE-SYSTEM §3). It ends with a blind-spot test and an "OBSERVE GATE — PASS" line (example run `jobs/tldr-working-review/runs/2026-11-13-0504/working-memory.md`). |
| PLAN | the plan section of the same working memory: chosen work + **success check written before Execute** | "transforms the evaluated context into a plan … with the Verify evidence defined before Execute begins" (PHASE-SYSTEM §4); "compare alternatives, select an outcome and work tree, allocate authority and ownership, and define evidence" (job-forms). |
| EXECUTE | the artifact + an EXECUTE section saying what was done | "transforms the plan into the artifact; a deviation returns to Plan in writing" (PHASE-SYSTEM §4). |
| VERIFY | a VERIFY section: checks against the Plan's success checks, PASS/FAIL per item, with evidence | "tests the claimed effect on the artifact itself" (§4). Reviewer seats each return PASS/FAIL with evidence. Later scoped down: per-change = owner-eyes phone-in-motion seat + the checks the diff touches; the full panel only at milestones (PHASE-SYSTEM §5, Hadi 2026-11-05 ~09:27). |
| CONDENSE | (a) a CONDENSE section in the run record **and** (b) **edits applied in place to the job's own instruction layer** (`instructions/INSTRUCTION.md`, guards), plus (c) new pending jobs. Some homes also kept a running `CONDENSE.md` (JOB-SPINE: "each sweep appends its entry there"). | See §2. |

Folder layout of one job (muse-harness `AGENTS.md`, "Job system"; departments `jobs/tldr-working-review/`):
```
jobs/<job-slug>/objective.md        purpose + done-when + effectiveness definition
jobs/<job-slug>/instructions/INSTRUCTION.md   explicit steps per phase (the instruction layer; Condense edits it)
jobs/<job-slug>/instructions/guards/          reviewer prompts (e.g. guards/codex-condense.md)
jobs/<job-slug>/AGENTS.md           home rules
jobs/<job-slug>/runs/<timestamp>/working-memory.md   one per run: OBSERVE·PLAN·EXECUTE·VERIFY·CONDENSE sections
jobs/<job-slug>/done.md             exists = job closed (why, replaced by what)
jobs/REGISTER.md + JOB-16 job ledger   inventory of all jobs, state read from each job's own file
```
Cron bodies held only a one-line pointer to the instruction, never a copy (harness AGENTS "Cron bodies carry a one-line pointer"). Each job's state: cycle number, phase, owner, next action (job-forms "Required job anatomy"). Claims/collision control: worker, claim time, intended increment, affected surfaces, branch/PR, normally a 90-minute lease (`docs/continuous-work-system.md` "Claims and collision control"). One job = one PR on a focused branch. Merge = complete; close without merge = not completed (`docs/job-pr-protocol.md`).

## 2. What "Condense" meant exactly

Condense was **not a summary of finished work**. It was **the learning write-back**, and the only phase allowed to show a deliverable to Hadi.

1. **The only route to Hadi.** "Condense is the only phase that may present a deliverable to the owner … only a deliverable whose Verify panel pass stands complete" (PHASE-SYSTEM §5, Hadi 2026-11-02 00:43). Nothing still in Execute or Verify, and nothing with a FAIL, is ever shown to him as progress.
2. **Three questions.** "what did this experience teach? what improves the instruction layer (written in, this cycle)? and what other jobs does this experience call for — created now as pending jobs … A cycle whose Condense spawns no job and records no no-new-job finding has not finished condensing" (§5).
3. **Four legs, the "Maturity Mechanism"** (PHASE-SYSTEM §8, Hadi 2026-11-01: "instruction layers are DEVELOPED, not filled"):
   - 8.1 the lesson, quoted against the instruction's current text
   - 8.2 the change **applied in place, not appended** ("the passage it replaces is edited in the same pass … names the file + the passage changed")
   - 8.3 **a next-cycle effect check**: a named probe the next run's Observe runs first and records as TOOK EFFECT / DID NOT / NOT YET TESTABLE
   - 8.4 audits sample those entries
4. **Honest maturity labels.** "Demonstrated means done in a run, with evidence. Candidate means proposed, not yet proven. Planned means intended" (CORE_PRINCIPLES 7).
5. **Effectiveness verdict every cycle** (PHASE-SYSTEM §4 amendment, Hadi 2026-11-04): "what this cycle changed that matters … or NO EFFECTIVE CHANGE". That verdict forces an instruction fix in the same cycle. Later hardened to **Rule 21** (muse-backup `MEMORY.md` l.82, Hadi 2026-11-15): "same instruction in = same behavior out. Every cycle's Condense MUST land at least one evidence-derived instruction change."
6. **Gate line.** Every run record ends with "CONDENSE GATE — PASS" naming file, line, old → new and the evidence (tldr INSTRUCTION.md §CONDENSE step 4). Real example (working-memory 2026-11-13-0504 §CONDENSE): "three one-sentence fixes for three distinct evidenced defects … All three edits read back".
7. **Split big work into short cycles.** "Condense is the heartbeat, not the finish line" (COMMON_WAKE_RULES §8, Hadi 2026-11-13 03:25).

So "condensed jobs", in Hadi's sense: verified results flow into a Condense that **(a) presents the verified change to him, (b) rewrites the instruction layer (for us, the playbooks/STANDARDS/plans) so the next job does better, and (c) spawns the next observe/plan jobs**.

## 3. Hadi's corrections to that process, most important first

1. **"NOT EFFECTIVE IS SABOTAGE"; ceremony is fake work.** On 2026-11-17 00:21 he confronted Luna over 119 TLDR cycles of "reviewing, counting, sustaining verdicts … measuring activity not progress" (muse-backup `memory/2026-11-17.md` l.141). Rule: a job exists only to be effective, judged per token (PHASE-SYSTEM §4, "common-sense objective", 2026-11-03).
2. **Don't add your own bureaucracy.** On 2026-11-15 00:24 he ordered Luna to remove the "garbage principles/concepts I added … without discussing them" (muse-goals `hidden_files/luna-design-audit-2026-11-15.md`): a kill criterion, radial scores, verdict-as-gate, calibration gate, silence on no-change. "a little freedom for variation, not freedom to destroy his designs."
3. **A verdict is a signal, not a gate; jobs never block** (COMMON_WAKE_RULES §14, Hadi 2026-11-15; NO-BLOCK, muse-backup MEMORY l.110). If the verdict is true, fix the thing. If it's false, fix the judge. Either way the work continues.
4. **Fix it in the same run, never only report it** (COMMON_WAKE_RULES §12; muse-backup 2026-11-13 l.301, 03:56): "Reporting a failure plainly fixes nothing."
5. **Every job is a real directory with its own explicit phase steps**, not a label in a shared file (muse-backup 2026-11-13 l.268–270, 03:45–03:53).
6. **Verify scope** (PHASE-SYSTEM §5 amendment, 2026-11-05): the 12–14-seat panel per change was too heavy. Per change, run the owner-eyes check (phone size, in motion) plus the checks the diff touches. Run the full panel only per finished unit. Never grade against your own previous version; grade against the professional reference.
7. **Phone, motion, served copy.** Verify on the rendered surface at the reader's size, while it plays, on the served copy. A stills-only score never governs (PHASE-SYSTEM R2, R14, "playing pass"). This is the same lesson as our "CHECK THE DELIVERED THING".
8. **Observe first, never jump to action** (PHASE-SYSTEM §3 and R13, 2026-11-02: "why do I have to remind you every time to do the research first").
9. **Hadi approves a job's bounded outcome before it is created.** Routine execution within approved scope needs no re-asking (`docs/job-pr-protocol.md` "Hadi approval before job creation").
10. **Keep documents short.** PR body under 600 words; "replace stale current state instead of stacking overrides" (job-pr-protocol). In practice Luna's files bloated badly: the TLDR INSTRUCTION.md was 84 KB, REGISTER.md 616 KB, and JOB-16 was 1.4 MB before archiving. That is the failure to avoid.
11. **Dyslexic format and audio first** on every report (TLDR_RESEARCH.md §2, items 4–5).
12. **Retire a job whose objective is wrong; don't patch it** (departments `jobs/tldr-working-review/done.md`: "its objective was garbage … replaced by a fresh directory, not patched in place").

## 4. Mapping onto Section Zero (fits what 718cb489 already built in DISPATCH.md and COMMON.md §4)

The stages are the same as Hadi's five. Luna's run sections become our separate docs, each its own job and commit:

| Hadi's stage | Our doc | Luna equivalent | Where |
|---|---|---|---|
| OBSERVE | `OBS-n` observation doc (findings table, evidence frames, options) | working memory, Observe | Drive working/observe `1U-qvzfs9XowYifD3nuWVcyx-yzNdsZAc` |
| PLAN | `PLN-n` instruction doc + execution list (one row = one EXECUTE job, success check per row written now) | Plan + success checks | working/plan `1fys6iQKMUP1asivREnngJvySJCk8Y-xN` |
| EXECUTE | `EXE-J` execution log + one commit on `muse/sz-<stretch>` | Execute | working/execute `1YnWuV2Bf1t0mgqRcTsly4hOnK6SQHERg` |
| VERIFY | `VER-J` verdict PASS/FAIL. A FAIL **is** the next fix instruction, never a stop. | Verify (change-scoped) | working/verify `1p8UUg7D7dBuMEMXBCZWJaBA7D3Ul6Ghf` |
| CONDENSED | `CND-n` (format below), written after the integrator merges VERIFIED work | Condense | working/condensed `1qmwtinO0fLGJkKUwd4KKhtgBo0twbl0C` |

**CND-n format (replaces the interim template in COMMON §4).** Keep it to one screen; Hadi listens while driving.
```
# CND-<n>: <stretch/topic> → v<NN> (<sha7 link>)       upstream: VER-J… / EXE-J… / PLN-n      agent, start/end EST
1. SHOWN TO HADI (only VERIFIED + MERGED): one line per change, beat + time, before/after image or clip link.
   Live player version line checked at 412×915: yes/no.
2. EFFECTIVENESS: what changed in the video that matters (count of defects closed / beats improved), or NO EFFECTIVE CHANGE + why.
3. LESSONS → INSTRUCTION LAYER, applied in place (not appended): file (playbooks/<CAT>.md, STANDARDS.md, DISPATCH.md, a stretch plan),
   passage old → new, the evidence that taught it, label demonstrated | candidate.
   At least one per CND unless the evidence list shows none was taught.
4. NEXT-CYCLE EFFECT CHECKS: a named probe per change for the next OBSERVE/VERIFY to run first (e.g. "REVIEW of b026-030 shows
   no label below contrast 4.5:1"), result TOOK EFFECT / DID NOT / NOT YET.
5. MEASURED TIME: jobs merged, per-category durations vs STATS.md medians (lagging flagged).
6. NEW JOBS SPAWNED: OBS/PLN ids created from what this taught, or "none: <reason>".
7. HADI: taste items waiting (one at a time), or none.
```
The CND doc is the one thing the main chat sends to Hadi per merge, with voice. The TLDR links the CND docs since the last TLDR.

**How work becomes jobs:**
- **Five-beat stretch:** OBS (defect sweep incl. legibility over time + ChatGPT match for those beats) → PLN-stretch (execution list, file ownership per fragment) → Hadi consolidates the plan (his standing rule) → EXECUTE rows in parallel → VERIFY per row → merge → CND.
- **Ad-hoc observation** (a Hadi flag, any worker's finding, an observe sweep row): becomes an `OBS-n`, or a row in an existing one, → a small `PLN-n` improvement plan. Objective fixes go straight to EXECUTE without waiting for Hadi, because approval of the bounded scope already covers routine fixes (job-pr-protocol). Taste items go to Hadi first. Then VERIFY → CND.
- **Hadi's flags enter as OBSERVE input** ("OBSERVE is collaborative", PHASE-SYSTEM §7).

**What to take, and what to avoid:**
- Take:
  - every job writes a doc + a commit
  - success checks are written before Execute
  - Condense edits the playbooks in place and names a next-cycle effect check
  - verdicts never block: FAIL becomes the next instruction
  - the ledger reads each job's own doc, never memory
  - claims/locks with a lease, which matches `sz_job.py --lock`
  - nothing reaches Hadi except from CND (verified + merged)
- Avoid:
  - per-change mega-panels
  - growing instruction files and ledgers without pruning (replace stale state, don't stack)
  - inventing gates, kill rules or scores Hadi didn't ask for
  - report-only runs
  - counting activity as progress
  - silent no-change runs
