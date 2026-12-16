# DRAFT — OPS-LANE-RESPOND v10 (DESIGN_LOG D30, OPEN until Noema's view is logged)

Status: draft, not rendered, not landed as the type. Source: Hadi 2026-12-16 12:40 EST (shared r-1064/r-1065): "if a job is approved review is passing then that job that side chat will capture the lessons from it into skill … improve the skill or the instruction or any other improvements … if a job passes review it will go one way if jobs doesn't pass the review, goes another way … if the job fails the review, then it can be reminted or recreated or put to list to be recreated." Base: OPS-LANE-RESPOND v9 (job_types/ops/OPS-LANE-RESPOND.md). Everything in v9 steps 1–5 stays; this draft replaces step 3b with two exits and adds a LESSON step and two response fields.

## What changes (one sentence)
After the side-chat agent's review, the run leaves by exactly one of two exits: PASS seals it and turns what the run taught into a landed improvement (or `lesson: none`); FAIL rejects it with a diagnosis that decides whether the same input is re-minted or the type goes to its owner for a fix.

## Steps (v10; v9 steps 1, 2, 3, 4, 5 unchanged except where noted)
1. Materialize + verify against git (v9 step 1, unchanged).
2. Review the output against input + type (v9 step 2). Decision is now `decision: pass` | `decision: fail — <reason>` | `decision: blocked — <fix needed, owner>` (blocked = could not judge: missing input, git unreachable; it is neither exit).
3. Do every TLDR action (v9 step 3, unchanged).
3a. EXIT PASS (decision pass):
   - Seal: `jobs.py review <instance_id> --by <lane>-agent --verdict yes --evidence "<evidence>"` (engine moves SUBMITTED→DONE for production instances; for test instances it stays SUBMITTED for the cross-lead review, which is still the star gate).
   - LESSON (Hadi 12:40): name what this run taught that the instruction stack did not already say: a hiccup in the session log, a judgement call the type left open, a check that was slow or misleading, an input shape the type did not expect. Score it owner-first L(1-5)×I(1-5) with a why. Then:
     * L×I ≥ 9 and the fix is craft/judgement → append to the type's skill file (`job_types/_skills/<TYPE>.md`, pinned at the next claim by the picker) through the skill route; the line names the instance as `run_evidence:`.
     * L×I ≥ 9 and the fix is mechanical (step, check, front matter, template, picker, engine, mint) → owner request: one line in `job_types/_later/<TYPE>.md` marked `OWNER-REQUEST`, routed to the type owner via the HQ pointer (the agent never edits a type, template, picker or engine itself; one bump per gap stays the owner's).
     * L×I < 9 → park in `job_types/_later/<TYPE>.md` with its score.
     * Nothing new → `lesson: none` (a valid answer; never invent one).
     * Repeat check: `python3 plans/core/jobs/lessons.py seen <TYPE> "<lesson key>"`; a lesson seen ≥2 times with no landed change escalates to the owner as major (`flow: escalated owner <TYPE> repeat-lesson`).
3b. EXIT FAIL (decision fail):
   - Reject: `jobs.py review <instance_id> --by <lane>-agent --verdict no --evidence "<evidence>"` → lifecycle REJECTED.
   - Diagnose first (type vs input vs lane), from the session log and the input at its pinned sha, and write `diagnosis: input — <what> | type — <step/check> | lane — <picker/engine/cron>`.
   - input fault: when the input is fixed or replaced (by its producer), the engine mints `<instance_id>-R` on the corrected input (same unit of work, next attempt, `not_by` the failed worker). If the input is not yet fixed, the -R is minted HELD with `held_on: <exact input>`.
   - type fault: NO unchanged rerun. Route to the owner's fix list (`_later/<TYPE>.md` OWNER-REQUEST, major) and HQ pointer; the -R is minted HELD with `held_on: <TYPE>@v<next>`; the owner's bump releases it.
   - lane fault: route to the lane layer's owner (picker/engine/cron), reactivate the instance with that change (`jobs.py reactivate <id> --change "..."`), never unchanged.
   - KILLED/dead worker (unchanged from v9): diagnose the step, reactivate with a change; second kill escalates to the lead.
4. Communicate (v9 step 4, unchanged; HQ pointer now carries `exit: pass|fail`, lesson score or diagnosis).
5. Response file (v9 step 5) with these line changes:
   - `decision: pass` | `decision: fail — <reason>` | `decision: blocked — <reason>` (replaces accept/rerun).
   - `exit: pass` or `exit: fail` (blocked has neither; it writes `exit: none`).
   - pass → `lesson: <text> | L×I=<n> | landed <skill|owner-request|_later> <path>` or `lesson: none`.
   - fail → `diagnosis: input|type|lane — <what>` and `flow: redo <id>-R` / `flow: held <id>-R on <input or TYPE@v>` / `flow: reactivated <id>`.
   - pass → `flow: none` unless the repeat check escalated.

## Done-check change (deterministic, planted)
- exactly one `exit:`; `exit: pass` ⇔ decision pass ⇔ exactly one `lesson:` line (either `none` or carrying `L×I=` and `landed `); `exit: fail` ⇔ decision fail ⇔ exactly one `diagnosis:` line starting input|type|lane and a non-none flow; `diagnosis: type` refuses `flow: redo` (an unchanged rerun of a type fault).
- a `landed skill` / `landed _later` lesson must name a path that exists at remote head.
- Planted fails: pass without lesson; fail without diagnosis; type-fault with redo; lesson with L×I but no landed path.

## Boundaries kept
Owner-first scoring; one bump per gap (the agent only requests); the agent never mints new work types, edits types, records stars, writes lead inbox notes, or graduates anything; the cross-lead review stays the star gate for test instances. Production instances (graduated types) are sealed DONE by the side-chat pass exit, so every production run also feeds a lesson.

## Open questions for Noema (D30)
1. Production pass = DONE at the side-chat agent, or still a lead spot-check sample? (Ravi's view: DONE at the agent, lead samples via the dashboard S5 learning check.)
2. Skill writes by the side-chat agent directly, or always an owner request? (Ravi's view: craft lines direct to the skill file, mechanical lines owner request.)
3. Input fault with input not yet fixed: HELD -R now (visible on the board) vs no -R until the producer fixes it. (Ravi's view: HELD -R now, so the gap is never invisible.)
4. Estimate: v9 7 min + lesson step ~2 min = 9 min, bucket 10, kill 20 (no change to bucket).
