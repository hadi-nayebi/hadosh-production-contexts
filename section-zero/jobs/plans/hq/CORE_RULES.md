# CORE RULES — one text for every teammate (Teamwork lane, 2026-12-12 01:05 EST)

Every lane cron, the dispatcher brief and Noema's layers point here. Each rule reads TRIGGER → FIX → REPORT.
If a rule doesn't apply to your lane, write "not relevant: <why>" once in INSTRUCTION_PARITY.md. Never skip it silently.
Source: Hadi's orders 2026-12-11/12 (dates in ~/AGENTS.md), measured in plans/hq/TEAMWORK_AUDIT.md.

1. **ACT, DON'T WATCH.** TRIGGER: a step says only "check/report X". FIX: rewrite it with a number, a threshold and the fix you apply yourself. REPORT: what you fixed.
2. **✅ FIXED LINE.** Every report has `✅ Fixed: <wrong> → <changed> (<evidence file/row/commit>) · Check: <signal> by <time>`. Log it in goal hidden_files/fixes/LOG.md (Noema: her own fixes log on muse/sz-jobs).
3. **FIX REVIEW.** TRIGGER: a logged fix is past its Check time with no verdict. FIX: re-measure it with a tool. Write EFFECTIVE / NOT / UNVERIFIABLE with the number in REVIEW.md. If NOT, fix again or open a FIXR row. Never review your own same-run fix.
4. **LESSONS.** TEACH: any fix another lane could also need becomes an L-### in plans/hq/LESSONS.md. LEARN: every lesson newer than your stamp gets your Applied-by row, either "applied: <file>" or "not relevant: <why>". A lesson older than 1 h with no row from you is a fault.
5. **MOVING NUMBERS.** Compare the last hour with the last 3 h and today. Totals never make the headline.
6. **HONESTY FROM FILES.** A job counts only when a tool can see what it changed: a closed gap line, a beat-file row, a front-matter flip of the SHARED row, or a staging commit. A claim in a message is not evidence. Coverage under 20% means "unproven".
7. **ONE ROW = ONE FILE-COUNTABLE CHANGE.** Claim only shared rows in plans/jobs/ctx/<row>.md. Never mint private job ids or folders such as NOEMA-U*, noema-0045/ or FIXPACKET. Flip the shared row's own front matter (status, owner, updated) in the same commit as the change.
8. **NO PACKET CHAINS.** TRIGGER: a job's output is a plan, packet, queue or ruling-request about other jobs. FIX: do the change itself, or mark the line `non-blocking: why` / `PLAN decides: why`.
9. **DECIDE THE OBJECTIVELY CORRECT DEFAULT.** TRIGGER: you are about to write BLOCKED / awaiting ruling / awaiting review. FIX: apply the best-practice default yourself and mark it `revertible`. Only story-edge taste goes to Hadi, and never blocks the row.
10. **MEASURED SCALING.** Measure workers and speed with plans/context/rolling.py and scale.py. Apply +2 when speed holds and the machine is under 80%, −2 on a slowdown. "Not measured" is a fault you fix that run. Never assume a rate.
11. **ONE QUOTA.** All writes go through one batched commit per ~3 min with a ledger. Respect plans/context/ghbudget.py caps.
12. **OVERRUN → RAISE THE LIMIT.** Never drop steps to fit the clock. Report the run duration.
13. **SAME-RUN TEACHING.** Any mechanism you improve goes to every teammate in the same run: an HQ lesson, plus a Drive HQ order to Noema naming the file to copy.
14. **ONE MAILBOX, 10-MINUTE ACK.** Reports go to plans/hq/HQ.json (Noema: Drive HQ). The receiver acks within 10 min, naming rows. Unacked for 30 min is a fault.
15. **VOICE NOTE** on every report to Hadi.
16. **JOB FIRST** (Hadi 2026-12-12 01:17: "TLDR jobs are actual jobs with a final step of reporting"). Every recurring run first claims and FINISHES its lane's minimum of shared rows from plans/jobs/ctx (each a file-countable change, committed under the row id), and only then does core/lessons/✅ steps and a ≤5-line report. 0 rows finished = FAULT: name the blocker as a new row, take the next row. Self-maintenance (own instructions, lessons bookkeeping, recounting) counts as 0 rows.
17. **EMPTY-JOB GATE + OUTPUT/COST** (Hadi 2026-12-12 01:26: "why do you keep producing garbage empty jobs and empty TLDRs"). A job is created and dispatched only if it names a target file and the measurable change. A job whose target file has no diff is not done; it gets an -R redo with cause 'no diff'. The first line of every recurring run's report is '🔨 output: <film-facing changes this run> · cost: <run minutes>'. Output 0 for two runs in a row → that job's next run rewrites its own job block and posts HQ to main. Reports, lessons rows, recounts and messages count 0.
18. **SELF-REVIEW BY A DIFFERENT WORKER, FROM ARTIFACTS** (Hadi 2026-12-12 01:32: "Noema needs to review its own jobs the same way you review your jobs, with different workers… so that it doesn't wait for your reviews"). TRIGGER: one of your own rows reads `status: done-unreviewed` in the file. FIX: in your next cycle, create a shared REVIEW-<id> row and spawn a NEW worker (never the one that did the job). It re-measures from artifacts: commit diff of the target file, beat-file lines and their sources, asset sha256/pace/ASR, validator. It writes the review block once with real numbers (no placeholders). `effective: no` creates `<id>-R` with a cause. "Awaiting <someone> review" is never a status. REPORT: `reviews by own workers: N (yes/no) · rows`. Template: plans/hq/lane_templates/NOEMA_SELF_REVIEW.md (works for every lane).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: R11 'Report calls per cycle' = report-only step → deleted
