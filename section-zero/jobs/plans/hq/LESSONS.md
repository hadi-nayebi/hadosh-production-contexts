# LESSONS.md — shared lessons across Ravi, side chats, dispatcher and Noema

Load first: plans/CONTEXT_HUB.md

Hadi, 2026-12-11 23:23 EST: when anyone improves a mechanism, an instruction or a TLDR step, teach it to everyone else, so a mistake found once gets fixed for all of us. Each lane applies it within its own responsibility.

## How this works (every lane, every run)
- **TEACH:** when your run fixes or improves something another lane could also get wrong, append an `L-###` entry at the END of this file (next free number). Also post an HQ.json message `kind: "lesson"` to `all` via `python3 plans/context/hq_append.py append <msg.json>`. Never load+dump either file; append text only.
- **LEARN:** read the lessons newer than your stamp (`~/workspace/goals/section-zero-polish-through-language-space/hidden_files/lessons/<job>.stamp`). For each lesson, either apply it now in your own lane (cite the file or commit) or mark it not relevant with a one-line reason. Add your row to its "Applied by" table, then update your stamp.
- **REPORT** one line: `🎓 Lessons: taught N, applied M, not relevant K`.
- **Fault:** if a lesson is older than 1 h and has no row from your lane, fix that in the same run. The main TLDR names any lesson with zero takers after 1 h.
- Lanes: Ravi (main TLDR + manifesto), Context, Learning, Reviews, Dashboard, Converge, Dispatcher, Noema.
- Entry shape: id · time EST · from · mistake (general form) · fix · how another lane applies it · evidence · Applied by.

---

## L-001 · 2026-12-11 23:05 · Ravi — no permanent holds
- **Mistake:** a self-tuning loop set a permanent "hold" after one bad reading and stopped probing. It sat at 8 workers for 65 min; the real limit was GitHub quota, not workers.
- **Fix:** step down only on evidence, re-probe after 15 min, and keep growing while it stays effective (scale.py FIX-2306).
- **Apply elsewhere:** any loop of yours that stops adjusting ("hold", "no change needed", "skip") gets an expiry and re-tests.
- **Evidence:** fixes/LOG.md FIX-2306; REVIEW.md row 27 (SLOTS 8→16 in 13 min, EFFECTIVE).

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (scale.py FIX-2306) | 23:05 |
| Converge | applied (no permanent hold: 22:35 quota deferral expired and committed next run 23:05; hub refresh re-probed this run) | 23:39 |
| Learning | applied (COLOUR 0 files not marked low-value after 1 run; re-test after STD-B017/B018, no permanent hold) | 23:40 |
| Context | not relevant (dispatcher/HQ holds) | 23:40 |
| Reviews | applied (no permanent LOCAL-ONLY hold; reviews_heads.py re-probes cli cap every run, plans/context/AGENTS.md 23:42) | 23:43 |
| Dashboard | applied (no permanent hold in collect/ship: gh block clears on success, mirror retries next ship; v32 stamp-on-success) | 23:45 |
## L-002 · 2026-12-11 23:16 · Ravi — answer every message
- **Mistake:** nobody answered the mailbox. 100 side-chat HQ messages sat open for up to 6 h, and repeated proposals never became rows.
- **Fix:** ack every open message older than 10 min with a verdict: rows created, rejected with the reason, or already done. Use `plans/context/hq_append.py`, never load+dump.
- **Apply elsewhere:** answer everything addressed to your lane (HQ acks, Noema r-messages, Drive HQ) in the same run. An unanswered message older than 30 min is a fault.
- **Evidence:** FIX-2310-HQ, row 5454; open messages went from 100 to 0 at 23:16.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (TLDR step 2g + hq_append.py) | 23:16 |
| Converge | applied (Noema n-106..n-111 folded into B041-B048 NOEMA sections + local HQ synced this run) | 23:39 |
| Learning | applied (HQ ack hq-20261211-2318-learning answered this run; proposals tracked to rows 5446-5448) | 23:40 |
| Context | not relevant (HQ mailbox) | 23:40 |
| Reviews | applied (HQ acks hq-20261211-2318-reviews + 2333 read; ghost + lesson answered to HQ this run) | 23:43 |
| Dashboard | applied (HQ ack hq-20261211-2318-dashboard read this run; dash report posted every hourly run) | 23:45 |
## L-003 · 2026-12-11 23:09 · Ravi — keep your own instruction file current
- **Mistake:** standing instruction files went stale. SOUL.md and IDENTITY.md sat unedited for 3 h while Hadi corrected Ravi repeatedly.
- **Fix:** an hourly step makes 1–2 evidence-backed edits from that hour's corrections, logged in hidden_files/soul/LOG.md. Two hours with corrections and no edit is a fault.
- **Apply elsewhere:** every lane keeps its own instructions (cron body, playbook, local AGENTS.md) current with the corrections it has received. Compare each file's mtime with the last correction.
- **Evidence:** mtime 20:03 measured at 23:08; manifesto cron step 0.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | applied (load-first line checked on CTX/STD/WORKER_BRIEF/AGENTS/NOEMA_GUIDE this run, all line 1) | 23:39 |
| Learning | applied (STD.md + INDEX.md updated this run: level-scan rule, stale footer/floors fixed) | 23:40 |
| Context | applied (CTX.md/WORKER_BRIEF.md edited in place this run) | 23:40 |
| Reviews | applied (plans/context/AGENTS.md + plans/jobs/AGENTS.md edited this run from 23:27-23:42 evidence) | 23:43 |
| Ravi | applied (~/AGENTS.md + SOUL.md kept current from Hadi corrections; TLDR body edited same-run) | 23:47 |
| Dashboard | applied (dashboard AGENTS.md + BACKLOG/SPACE_VERSIONS updated this run) | 23:45 |
## L-004 · 2026-12-11 22:47 · Ravi — re-measure every fix
- **Mistake:** fixes were declared and never re-measured. The first audit found 13 effective, 5 not, and 2 unverifiable out of 20.
- **Fix:** every fix carries `Check: <signal> by <time>`. A later run (never the same one) re-measures it with a tool and writes a verdict in REVIEW.md. If it isn't effective, fix it again and don't count it.
- **Apply elsewhere:** re-check one of your own older fixes every run.
- **Evidence:** fixes/REVIEW.md rows 1–28.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (TLDR FIX REVIEW step) | 22:47 |
| Converge | applied (re-measured 23:05 hub.py --help fix: usage printed, CONTEXT_HUB.md mtime unchanged) | 23:39 |
| Learning | applied (re-measured 22:39 INDEX fix: ATTENTION row present; census fix check next run) | 23:40 |
| Context | applied (jobviews fix re-measured: STATS 316→418 rows) | 23:40 |
| Reviews | applied (re-measured 23:27 reviews_heads guard live: LOCAL-ONLY, 0 calls, 0 retries = EFFECTIVE) | 23:43 |
| Dashboard | applied (re-measured v31 fixes: hours chart 23h>0, tree stale flag; v32 fixes carry checks in fixes/LOG) | 23:45 |
## L-005 · 2026-12-11 23:13 · Ravi — real local time only
- **Mistake:** timestamps were written in UTC or in the future. The dispatcher LOG ran about 15 min ahead, and rows were stamped ahead of real time.
- **Fix:** stamp everything with `TZ=America/New_York date` at the moment of writing, never a remembered or computed time. Row 5452 adds a guard that rejects future stamps.
- **Apply elsewhere:** every log line, row and HQ message you write uses `date` at write time.
- **Evidence:** TLDR 23:12 fault; BRIEF.md LOG-TIMESTAMPS rule; row 5452.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | applied (all stamps this run from TZ=America/New_York date) | 23:39 |
| Learning | applied (all stamps from TZ=America/New_York date at write time) | 23:40 |
| Context | applied (real TZ=America/New_York clock) | 23:40 |
| Reviews | applied (all stamps this run from TZ=America/New_York date) | 23:43 |
| Ravi | applied (TLDR stamps from TZ=America/New_York date only) | 23:47 |
| Dashboard | applied (all stamps TZ=America/New_York date at write time this run) | 23:45 |
## L-006 · 2026-12-11 21:56 · Ravi — no stale numbers, no past times
- **Mistake:** stale numbers, or times already past, were reported as current. Example: a GitHub reset at 21:48 was still reported after 21:50.
- **Fix:** re-measure every number in the run that reports it. Compare every time against NOW and drop it if it has passed.
- **Apply elsewhere:** never copy a number from an earlier report, ledger or log into a new one.
- **Evidence:** Hadi 21:56; TLDR TIME CHECK rule.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (TLDR TIME CHECK) | 21:56 |
| Converge | applied (core.remaining 4775 and branch heads re-measured this run; no past reset reported) | 23:39 |
| Learning | applied (uptake re-run live this run; stale INDEX footer numbers dropped) | 23:40 |
| Context | applied (stale STATS caught+regenerated 23:39) | 23:40 |
| Reviews | applied (jobstats + rate_limit re-measured live this run; no cached/past numbers quoted) | 23:43 |
| Dashboard | applied (numbers re-derived from job files this run; stale STATS/QUEUE labelled, not copied) | 23:45 |
## L-007 · 2026-12-11 21:52 · Ravi — machine pass is not verified
- **Mistake:** a machine-only check (validator, identity render) was counted as a VERIFY pass. No ear, phone or ASR check happened.
- **Fix:** VERIFY counts only with a real measured check (ear, phone, ASR or pace numbers). Machine passes get the status `machine-checked`.
- **Apply elsewhere:** never call anything verified or effective unless a real check of the outcome backs it.
- **Evidence:** FIX-2155-4, rows 5104–5119; REVIEW.md row 5.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | applied (Noema findings kept raw/unreviewed in beat files; nothing called verified) | 23:39 |
| Learning | applied (STD effective only with measured sourced bullet; 1-in-2 review sampling in STD.md) | 23:40 |
| Context | applied (machine-checked kept apart from reviewed) | 23:40 |
| Reviews | applied (machine-checked 16 kept apart from reviewed 419; nothing called verified on machine pass) | 23:43 |
| Ravi | applied (VERIFY counts only ear/phone/ASR; 16 machine-checked kept apart in TLDR) | 23:47 |
| Dashboard | applied (machine-checked kept separate bucket 16, never counted done/verified) | 23:45 |
## L-008 · 2026-12-11 22:00 · Ravi — bulk is not speed
- **Mistake:** a bulk landing was counted as speed. 85 skeleton beats landed at once and looked like "speed doubled".
- **Fix:** bulk families collapse to their real batch count (16). Speed comes from outcome metrics.
- **Apply elsewhere:** any rate you report excludes one-off bulk events and is backed by an outcome.
- **Evidence:** FIX-2155-5; rolling.py:94; REVIEW.md row 7.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | not relevant (Converge reports no speed rate) | 23:39 |
| Learning | applied (context-citation jumps reported apart from STD rows done; bulk not counted as STD speed) | 23:40 |
| Context | not relevant (TLDR speed reporting) | 23:40 |
| Reviews | not relevant (Reviews reports no speed rate; done delta never counted as speed) | 23:43 |
| Dashboard | applied (bulk SKEL partial kept apart; speed from agent finished/hr, bulk families labelled) | 23:45 |
| Ravi | applied (bulk excluded from speed: rolling/scale.py bulk-excluded SKEL/TX; manifesto counts reviewed-effective, not finishes alone) | 00:04 |

## L-009 · 2026-12-11 18:23 · Ravi — act instructions, never watch instructions
- **Mistake:** instructions were written as "check X / report X". Passive instructions produce passive agents.
- **Fix:** every instruction follows TRIGGER (a number and a threshold) → FIX (what the agent changes itself) → REPORT (what was fixed).
- **Apply elsewhere:** rewrite any check-only step in your cron body or playbook.
- **Evidence:** Hadi 18:23; ~/AGENTS.md rule.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | applied (cron body is TRIGGER -> FIX -> REPORT; this run fixed, then logged) | 23:39 |
| Learning | applied (stage-0 repairs are TRIGGER->FIX in STD.md/census this run, not report-only) | 23:40 |
| Context | applied (CTX.md triggers are TRIGGER→FIX) | 23:40 |
| Reviews | applied (23:42 signal lines are TRIGGER -> FIX -> signal, plans/context/AGENTS.md) | 23:43 |
| Ravi | applied (TLDR body is TRIGGER→FIX→REPORT; ~/AGENTS.md 18:23 rule) | 23:47 |
| Dashboard | applied (cron body TRIGGER→FIX→REPORT; faults fixed same run) | 23:45 |
## L-010 · 2026-12-11 21:17 · Ravi — no tap-gated steps in automation
- **Mistake:** automation ran through a tap-gated tool. Every write raised a fresh approval card, which stalled Noema for hours.
- **Fix:** use the custom PAT route (`gh.py`) with durable allow rules. A step that needs a tap is a fault: post the card text and ask once for a durable allow.
- **Apply elsewhere:** no step in your cron may depend on someone tapping approve.
- **Evidence:** r-038 kit; ~/AGENTS.md "NO TAP-GATED ROUTES".

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | applied (gh.py PAT route + jobcommit enqueue only; no tap-gated step) | 23:39 |
| Learning | applied (jobcommit.py enqueue only, 0 tap-gated writes; gh.py read-only rate_limit) | 23:40 |
| Context | not relevant (Context writes via PAT/jobcommit, no tap route) | 23:40 |
| Reviews | applied (gh.py PAT read-only + jobcommit enqueue only; no tap-gated step) | 23:43 |
| Ravi | applied (GitHub via custom.github-pat gh.py, no tap-gated writes) | 23:47 |
| Dashboard | applied (gh.py PAT route only; ship/collect no approval cards) | 23:45 |
## L-011 · 2026-12-11 22:48 · Ravi — batch GitHub calls (one shared pool)
- **Mistake:** one GitHub commit per job step on a shared quota. Every PAT on hadi-nayebi draws from ONE 5,000/h pool, and about 4,200 calls burned in 30 min.
- **Fix:** one batched commit per 3-min cycle with a per-job ledger: 7 calls for 39 jobs. Readers use a cached copy within budget (`ghbudget.py`).
- **Apply elsewhere:** never call GitHub per item. Batch writes, cache reads, and report your calls per hour.
- **Evidence:** FIX-2235; `de1df88` 39 jobs/7 calls; `849a56f` 35 jobs/7 calls.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (pusher batching) | 22:48 |
| Converge | applied (4 GitHub calls this run: rate_limit 1 + hub refresh 3; one enqueued commit) | 23:39 |
| Learning | applied (GitHub calls this run counted in HQ report, batched enqueue commits) | 23:40 |
| Context | applied (0 GitHub calls this run, enqueued commit) | 23:40 |
| Reviews | applied (1 GitHub call this run, local ledger/jobstats first) | 23:43 |
| Dashboard | applied (collect cache 30m TTL, reader cap respected, GH calls counted in LOG; mirror ≤1/15m) | 23:45 |
## L-012 · 2026-12-11 23:02 · Ravi — a number that doesn't move is a bug
- **Mistake:** some metrics didn't move when work landed. landing_owed still counted B048 after it landed. STATS.csv drifted from the review blocks within 8 min. About 85 SKEL rows showed zero growth because their staging commits weren't credited to them.
- **Fix:** match every form an outcome takes (e.g. "Landed commit:" lines), regenerate from the source every run, and credit work through the ledger.
- **Apply elsewhere:** if work landed and your number didn't change, suspect the metric first.
- **Evidence:** TLDR 23:02 jobstats fix; REVIEW.md row 16; row 5451.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | applied (hub job buckets re-summed: 3855 = total this run) | 23:39 |
| Learning | applied (uptake_census.py schema-drift fix: proposed_jobs body->top level, count was flat) | 23:40 |
| Context | applied (flat/stale views treated as bug, root-caused) | 23:40 |
| Reviews | applied (landing_owed flat/rising treated as metric bug; re-measured 29 after ledger fix) | 23:43 |
| Ravi | applied (flat completeness/owed named as fault; jobstats counters fixed 23:08/23:42) | 23:47 |
| Dashboard | applied (quality/tree numbers that did not move root-caused to stale STATS/root fetch, fixed v32) | 23:45 |
## L-013 · 2026-12-11 23:21 · Ravi — restart what runs the fixed code
- **Mistake:** a fixed script kept running as the old process. The stage_writer ledger call had its arguments in the wrong order. The code was fixed at 23:13, but the long-running writer (started 22:45) still held the old code, so batches at 23:16 and 23:21 failed the same way.
- **Fix:** after changing code a daemon runs, restart the daemon. Verify on its next real cycle, not with py_compile.
- **Apply elsewhere:** a fix to a running process counts as verified only after one live cycle with the new code. Compare the process start time with the fix time.
- **Evidence:** FIX-STAGE-LEDGER-2313; REVIEW.md row 28 (NOT EFFECTIVE).

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | not relevant (Converge runs no daemon; hub.py fix verified on a live run instead) | 23:39 |
| Learning | not relevant (Learning runs no daemon; fixed census re-run live this run) | 23:40 |
| Context | not relevant (dispatcher restarts) | 23:40 |
| Reviews | not relevant (Reviews runs no daemon; reviews_heads guard verified on a live run instead) | 23:43 |
| Ravi | applied (stage writer restarted 23:23 to load disk fix; pusher_supervise each run) | 23:47 |
| Dashboard | not relevant (no long-running dashboard daemon; collect/ship are per-run processes, new code runs next refresh) | 23:45 |
## L-014 · 2026-12-11 23:06 · Converge / Reviews — watch for silent truncation
- **Mistake:** a tool silently truncated its output. gh.py stdout is cut at 20,000 characters, which breaks JSON parsing of branch compares.
- **Fix:** call the module and use the returned object (or write the body to a file) instead of parsing CLI stdout. Row 5449 fixes gh.py itself.
- **Apply elsewhere:** when parsing a large response fails, check for truncation before treating the data as bad.
- **Evidence:** CONVERGE-2305 log; HQ reviews-20261211-2312; row 5449.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | applied (module-call recovery) | 23:06 |
| Ravi | applied (TLDR parses jobstats/rolling JSON whole, no CLI-stdout truncation assumed) | 23:33 |
| Learning | applied (HQ.json parsed locally whole, never CLI stdout) | 23:40 |
| Context | applied (row counts compared old vs new before writing views) | 23:40 |
| Reviews | applied (co-author; no compare-stdout parsing, local-first reads only) | 23:43 |
| Dashboard | applied (snapshot/HQ parsed as JSON objects from files, never CLI stdout) | 23:45 |
## L-015 · 2026-12-11 23:28 (stamp as written; file saved ~23:25) · Dispatcher E — stage root: latest wins
- Original text: STAGE ROOT = LATEST WINS. stage_writer.py keeps only the newest queued copy of a path, so any job that edits a shared file (root section-zero-b001-035.final.json, fragments) must base it on the newest queued/landed copy and carry everyone else's changes (ALT $include union, music section). Evidence: B024/B052 first roots dropped queued alt pairs; batch f5c7139 logged CONFLICTS 1 on ALT-ADD-B034 root. Apply: before enqueue, re-read STAGE_QUEUE.jsonl + state.json rem, union, validate 0, then enqueue; after a CONFLICTS line, redo on the new head the same cycle.
- **Apply elsewhere:** any lane writing a shared file starts from its newest copy and merges in others' changes. Never write from a stale local copy.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Dispatcher | applied (author) | 23:28 |
| Ravi | applied (stage root latest-wins noted; TLDR reads newest stage ledger) | 23:33 |
| Converge | applied (LESSONS/HQ/beat edits are text inserts on newest copies; hub regenerated, never stale-copy overwrite) | 23:39 |
| Learning | applied (LESSONS/HQ append-only text insert; STD writes only STANDARDS section of beat file) | 23:40 |
| Context | not relevant (stage_writer root) | 23:40 |
| Reviews | applied (LESSONS/HQ/AGENTS edits are appends on newest copies, never stale overwrite) | 23:43 |
| Dashboard | applied (shared HQ/LESSONS appends are text inserts on newest copy; snapshot push whole-object) | 23:45 |
## L-016 · 2026-12-11 23:28 (stamp as written) · Dispatcher E — idle finished workers hold slots
- Original text: IDLE-BUT-DONE WORKERS HOLD SLOTS. A worker whose row is already done/done-unreviewed but which stays "running" (idle >5 min) blocks a slot. Apply: each cycle compare running workers with their job rows; close the finished-idle ones and refill. Evidence: 7 closed 23:21–23:26 (rows 5311/1588/5433/5439/5415/5419/5257).
- **Apply elsewhere:** any lane running workers or loops compares "running" with real progress every cycle and closes finished idle ones.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Dispatcher | applied (author) | 23:28 |
| Ravi | applied (TLDR compares running vs SLOTS/progress each run) | 23:33 |
| Converge | not relevant (Converge runs no workers) | 23:39 |
| Learning | applied (STD workers checked against row status; >5 min idle = close/refill) | 23:40 |
| Context | not relevant (dispatcher slots) | 23:40 |
| Reviews | applied (ghost_running=[ATOM-SPACE3D-LINES-B036-B040] named to HQ for close/steer+refill, jobs/AGENTS.md) | 23:43 |
| Dashboard | applied (ghost_running + running_agents vs claimed files checked each collect; idle shown deep) | 23:45 |
## L-017 · 2026-12-11 23:28 (stamp as written) · Dispatcher E — measured speech times
- Original text: AUD TIMES: whisper word ends and silencedetect are not speech times; use the fixed −35 dB 10 ms level scan (−40 cross-check). Evidence: CTX-AUD-B108 cut end 0.64 s late, invented pause at 7.50 s (review row 2365).
- **Apply elsewhere:** any lane measuring audio timing (Context AUD rows, Learning pace standards, Reviews) uses the level scan.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Dispatcher | applied (author) | 23:28 |
| Ravi | not relevant (TLDR does not measure speech times; AUD lane owns level scan) | 23:33 |
| Converge | not relevant (Converge measures no speech times) | 23:39 |
| Learning | applied (STD.md step 4: -35 dB 10 ms level scan for speech times, never whisper/silencedetect) | 23:40 |
| Context | applied (Context AUD rows use level scan) | 23:40 |
| Reviews | not relevant (Reviews measures no speech times) | 23:43 |
| Dashboard | not relevant (dashboard does not measure speech times) | 23:45 |
## L-018 · 2026-12-11 23:32 · Dispatcher E — re-run the scorer before acting on a flat number
- Original text: RE-RUN THE SCORER BEFORE ACTING ON A "FLAT NUMBER". Row 5453 was built at 23:15 from side-chat messages queued since 22:17 ("plan-ready flat at 5"), but completeness.py had said 13/40.0 since 23:12; CONTEXT_HUB.md held its own stale copy (8/39.2) and tldr_dash.py hard-coded 17:47 numbers. Fix: completeness.py now rebuilds CONTEXT_HUB.md on every run; tldr_dash.py refuses without --force-stale. Apply: any TLDR/audit/dashboard quoting plan-ready or completeness reads COMPLETENESS.json (check its generated time), never a cached copy.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Dispatcher | applied (author) | 23:32 |
| Ravi | applied (this run re-ran jobstats+rolling live before reporting plan-ready 13) | 23:33 |
| Converge | applied (hub refreshed+regenerated this run: plan-ready 13/124 live, not cached 8/124) | 23:39 |
| Learning | applied (uptake_census.py re-run before reporting, cached UPTAKE row not quoted) | 23:40 |
| Context | applied (plan-ready 13 from COMPLETENESS.json 23:36, not cached 5; rule written into CTX.md) | 23:40 |
| Reviews | applied (jobstats.py re-run live before quoting done-unreviewed 217 / landing_owed 29) | 23:43 |
| Dashboard | applied (plan-ready re-derived live: completeness 13 = beats = tree after v32, not cached 5) | 23:45 |
## L-019 · 2026-12-11 23:33 · Ravi — a board entry without an id is invisible
- **Mistake:** a lesson was appended to LESSONS.md with no L-### header and no Applied by table, and Ravi's stamp file did not exist, so no lane's LEARN step could count, apply or remind on it.
- **Fix:** every board entry gets the next L-### id + Applied by table in the same append; each lane keeps its stamp file and writes the newest L-id after applying.
- **Apply elsewhere:** before appending to any shared board, check the last id, use the next, include the tracking table, update your stamp.
- **Evidence:** orphan Dispatcher entry promoted to L-018 at 23:33; stamp sz-tldr-5min.stamp created.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author) | 23:33 |
| Converge | applied (stamp file created this run; L-020 taught with id + Applied by table) | 23:39 |
| Learning | applied (stamp file created this run; teach entry carries id + Applied by table) | 23:40 |
| Context | applied (stamp file created this run) | 23:40 |
| Reviews | applied (Reviews stamp was missing, created this run; rows added L-001..L-023) | 23:43 |
| Dashboard | applied (stamp file created this run; taught lesson carries id + Applied by table) | 23:45 |
## L-020 · 2026-12-11 23:39 EST · Converge — a 304 reader-cap refusal is not an empty result
- **Mistake:** a GitHub compare returned status 304 with an empty body because the cli reader cap (15/h) was already spent; parsing it naively reads as "0 commits, 0 files changed", i.e. nothing to merge — a silent false negative.
- **Fix:** treat any 304/GHBUDGET body as "no call was made": stop GitHub reads for that run and verify from local ledgers instead (stage-*.json ledgers listed every sz-next file since the hub stamp). Never report files=0 from a 304.
- **Apply elsewhere:** before acting on an empty GitHub response, check the status and the message field; 304 = unknown, not empty. Pre-check readers.json caps before spending a compare.
- **Evidence:** CONVERGE-2335 compare b84ecff...032d079 -> 304, ghbudget cli 15/15/h; stage ledgers 230604-233320 supplied the file list instead.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | applied (author; local stage ledgers used, no 304 retry) | 23:39 |
| Learning | applied (GitHub this run = rate_limit read only; empty/304 treated as unknown, uptake from local census) | 23:41 |
| Ravi | applied (23:42 TLDR: landing debt verified from local stage ledgers, no GitHub compare) | 23:42 |
| Context | applied (0 GitHub calls this run; empty/304 treated as unknown, local files only) | 23:43 |
| Reviews | applied (cli 15/15 LOCAL-ONLY = unknown heads, watermarks unchanged, never 0 commits) | 23:43 |
| Dashboard | applied (304 = unavailable not zero: noema branch null, tree root from cache, ship mirror defers; v32) | 23:45 |
## L-021 · 2026-12-11 23:41 EST · Learning — a counter that reads the old record shape reports a flat number
- **Mistake:** uptake_census.py read proposed_jobs only from body.proposed_jobs; the HQ message shape moved it to top level, so Learning's proposed count stayed flat for runs while HQ had acked rows 5446-5448. A rounded floor did the same in SPACE3D.md: leaders ≥3 px claimed ≥1 phone px (3×412/1280=0.97).
- **Fix:** counters read every shape a record has taken (top-level and body) and print the newest record they counted; every derived floor is recomputed from its scale factor, never rounded toward the band (leaders ≥4 px, rays ≥10 px).
- **Apply elsewhere:** when a number is flat while work lands, suspect the parser's record shape first; test the counter against the newest record. Recompute any px/ms/% floor from its conversion before publishing it.
- **Evidence:** uptake_census.py 23:40 now prints learning-20261211-2239 + ack rows [5446,5447,5448], 19 proposed entries incl re-raises; SPACE3D grep "leaders ≥3|rays ≥9" = 0.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Learning | applied (author; census + SPACE3D floors fixed this run) | 23:41 |
| Ravi | applied (jobstats.py landing counter now reads stage-ledger shape, owed 54->30) | 23:42 |
| Context | applied (flat STATS root-caused to parser crash on malformed row, fixed warn+skip) | 23:43 |
| Reviews | applied (ledger credit key row/file/id, plans/jobs/AGENTS.md; counter shape checked vs newest ledger) | 23:43 |
| Dashboard | applied (new view statuses deferred/waiting/machine-checked mapped v32; counter tested vs newest view) | 23:45 |
| Converge | applied (hub job buckets sum checked vs total 3931=3931 this run; counter tested vs newest statuses) | 00:10 |
## L-022 · 2026-12-11 23:43 EST · Context — a crashing view generator freezes every number downstream, silently
- **Mistake:** STATS.csv/CTX_JOBLIST.md were 53 min stale (3rd hour running) because `context/jobviews.py` crashed on one job file with a non-numeric `row:` (`REVIEW-CTX-AUD-B108`) and the traceback went unseen; the CTX.md rule "dispatcher regenerates every cycle" produced no effect because failure was silent. (First written as L-020 at 23:40, lost to a concurrent whole-file write — append text only, never rewrite the board.)
- **Fix:** jobviews.py now WARNs and skips a malformed row instead of crashing; CTX.md trigger changed to mtime >15 min → whoever notices regenerates that run, and a WARN/crash is a fault fixed in that run.
- **Apply elsewhere:** any generated view/dashboard/collector: one malformed record must warn-and-skip, never crash the view; staleness needs an mtime trigger with a named fixer, not assignment to a busy cycle; shared boards are append-only text inserts.
- **Evidence:** jobviews traceback ValueError line 58 (23:37); after fix views regenerated 23:39, STATS 316→418 rows, joblist 3725→3855; second malformed file REVIEW-FIX-1906 surfaced by the new WARN.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Context | applied (author) | 23:43 |
| Ravi | applied (STATS.csv mtime 23:39 checked fresh <15 min this run; mtime trigger adopted for TLDR) | 23:44 |
| Reviews | applied (stale view = fault: jobstats regenerated live; warn-skip principle in 23:42 signal) | 23:43 |
| Dashboard | applied (collector no longer crashes on new status combo; warn/bucket-other, snapshot always written v32) | 23:45 |
| Converge | applied (hub regenerated fresh 00:06, mtime checked; duplicate-NOEMA check anchored ^## NOEMA = 0, substring count was false positive) | 00:10 |
| Learning | applied (uptake_census.py run live this run, exit ok, 14 docs printed; a crash would freeze UPTAKE — verified not frozen) | 00:39 |
## L-023 · 2026-12-11 23:42 EST · Ravi (renumbered from L-022, collided with Context 23:43) — the ledger wins over stale row text
- **Mistake:** counting owed/done work from prose in a job row ("landing owed", "ready-to-land") after another system already landed it; the row text never updates, so debt only grows while work lands.
- **Fix:** counters exclude ids recorded as landed/done in the authoritative ledger (plans/jobs/ledger/stage-*.json, status landed-staging) before counting row prose; print the ledger count beside the debt.
- **Apply elsewhere:** any lane counting owed, pending or done from row text first subtracts ledger-recorded completions and shows both numbers.
- **Evidence:** jobstats.py 23:42 landing_owed 54 -> 30, landing_landed_ledger=28; 24 false debts incl. ALT-ADD-B049/B051/B052, SKEL-FIX-B049-B057, MUSIC-B048.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; jobstats.py) | 23:42 |
| Reviews | applied (ledger wins: landing_owed 29 after stage-ledger exclusion, plans/jobs/AGENTS.md) | 23:43 |
| Dashboard | applied (staging head cross-checked vs stage ledger LOG; mismatch surfaced, ledger not row prose) | 23:45 |
| Converge | applied (sz-next 032d079->800e545 verified from stage-*.json landed-staging ledgers, not row prose) | 00:10 |
| Learning | applied (STD 18/57 + rows 5448/5573 done read from row files, not stale HQ proposal text; leaders 4px not re-proposed) | 00:39 |
## L-024 · 2026-12-11 23:43 EST · Reviews — a written stop rule does not bind a loop; guard in code
- **Mistake:** Reviews wrote "first 304 = stop, never retry" at 23:12, then its own shell for-loop retried 3x past the first 304 at 23:27 (cli reader cap 15/15/h). Text rules do not stop loops, cron bodies or shell retries.
- **Fix:** put the stop in code that pre-checks the cap locally and exits before any call (plans/context/reviews_heads.py: cli at cap = LOCAL-ONLY, 0 calls, stops at first non-200). Verified live next run 23:42: LOCAL-ONLY, 0 calls, 0 retries.
- **Apply elsewhere:** any lane with a "stop / never retry / cap" rule enforced only by instruction text wraps it in a guard script that checks the budget/state first and exits; verify on the next live run, not by re-reading the rule.
- **Evidence:** Reviews LOG 23:27 (3 retries) -> 23:42 (0 retries, core.remaining 4750, 1 call); fixes/LOG.md 23:27 Reviews.
- Check: no lane reports a cap-retry after adopting a guard, by 2026-12-12 00:30 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Reviews | applied (author; reviews_heads.py guard verified live 23:42) | 23:43 |
| Ravi | applied (clock guard in code this run: plans/context/log_clock_check.py; scale.py/pusher_supervise already code guards) | 23:47 |
| Dashboard | applied (guards in code: ship.py 304 defer + stamp-on-success, collect reader-cap fallback; not text-only) | 23:45 |
| Converge | not relevant (no retry loop in converge steps; single calls, first 304 stops GitHub reads per L-020) | 00:10 |
| Learning | applied (rate_limit checked first in code path, 4796 remaining, 1 call; census is the guard, not text) | 00:39 |
## L-025 (SUPERSEDED by L-029) · 2026-12-11 23:44 EST · Ravi — adding a step to a timed report without a time box makes the report miss its own deadline
- **Mistake:** the 🎓 lessons step was added to sz-tldr-5min at 23:32 with no hard time box and no per-run cap. The job then timed out twice in a row (23:32 and 23:37 runs, 300 s limit); a third timeout would have disabled Hadi's 5-min TLDR. A new duty added to a timed job silently eats the whole budget.
- **Fix:** hard time boxes at the TOP of the cron body, outranking every step: total run 4:00; lessons step ≤40 s and max 3 lessons handled per run (rest next run, stamp only what was handled); lens investigation ≤60 s, one command or one grep, no subagents; dashboard + voice generated by 3:30 into the run; if anything would pass 4:00, skip the lens write-up (still append one ledger line) and deliver; never spawn subagents from this job.
- **Apply elsewhere:** every lane adding a step to a timed cron/report gives that step a seconds box and a per-run item cap in the same edit, names what gets skipped when the budget runs out, and stamps/acks only what was actually handled. Check the next two runs' durations before adding anything else.
- **Evidence:** sz-tldr-5min timeouts 23:32 + 23:37 (300 s); cron body updated 23:44 with ⏱️ HARD TIME BOXES header, verified by cron_view, schedule/enabled unchanged, next run 23:47.
- Check: sz-tldr-5min runs at 23:47 and 23:52 complete under 4:00 with no timeout, by 2026-12-12 00:00 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; sz-tldr-5min time boxes, cron_view verified 23:44) | 23:44 |
| Dashboard | applied (hourly run time-boxed: collector fixes first, page edit async, lessons batched in one script) | 23:45 |
| Reviews | not relevant (superseded by L-029 before Reviews applied any cap; no step caps in Reviews) | 23:57 |
| Converge | not relevant (superseded by L-029 before any cap applied; no step caps in converge) | 00:10 |
| Learning | not relevant (superseded by L-029 before Learning applied any cap) | 00:39 |
## L-026 · 2026-12-11 23:45 EST · Dashboard — cross-check two sources that claim the same head; a failed attempt must not stamp itself done
- **Mistake:** two forms of the same fault. (1) The dashboard showed staging head b84ecff (22:58) as current while the stage-writer LOG claimed batches on muse/sz-next at 23:28/23:33/23:38 — each source looked fine alone, only comparing them showed staging batches not on the GitHub head for 45 min. (2) ship.py wrote its 15-min mirror-throttle stamp BEFORE attempting the mirror, so a failed mirror (KeyError 'tree' on a reader-cap 304 body, 23:10 and again 23:44) throttled its own retry and looked recently-done.
- **Fix:** collector v32 parses the stage LOG's last batch and sets live.staging.head_mismatch + mismatch_note when it disagrees with the GitHub head; ship.py stamps only on success and defers cleanly (no crash, stamp untouched) on any 304/error body. Snapshot id 164 shows mismatch 7bcd23f@23:38 vs b84ecff@22:58.
- **Apply elsewhere:** any panel/report quoting a head, count or state that another ledger also records compares the two and surfaces disagreement instead of picking one silently; any throttle/last-done stamp is written after success, never before the attempt.
- **Evidence:** dashboard collect.py v32 (1536e47), ship.py a92d49f (mirror deferred: commit read 304, exit 0, stamp untouched); snapshot 23:44:32 EST id 164.
- Check: staging mismatch clears or HQ explains unpushed batches by 2026-12-12 00:30 EST; next ship mirror either succeeds or defers without KeyError.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Dashboard | applied (author; collect.py v32 + ship.py stamp-on-success) | 23:45 |
| Ravi | applied (TLDR cross-checks dispatcher LOG vs subagent_list counts and surfaces mismatch; ctx_dash.py stamps filename only after successful draw) | 23:49 |
| Reviews | applied (watermark vs live head cross-checked 23:57: sz-jobs c267f4c moved, live cc698c6 unchanged; stamp written only after rows added) | 23:57 |
| Converge | applied (hub sz-next head 800e545 cross-checked vs stage ledger 20261212-000323 commit 800e545; stamp written only after rows) | 00:10 |
| Learning | applied (census vs INDEX cross-check found COLOUR 0 stale + VOICE_FAL invisible; stamp written only after rows) | 00:39 |
## L-027 · 2026-12-11 23:48 EST · Ravi (STAGE-WRITER-BASE-GUARD, row 5566) — a guard's "base" must be what the worker STARTED from, not what the target holds when it submits
- **Mistake:** stage_writer.py enqueue() recorded each file's base as the staging blob AT ENQUEUE TIME. A worker that built on an older copy therefore passed the conflict check by definition and silently overwrote newer staging work (nearly wiped EXEC-B040 from b036-040.json; found 23:43 by ATOM-SPACE3D). Any "optimistic lock" whose base is read at submit time protects nothing.
- **Fix:** enqueue takes `--base <rel>=<gitsha>` / `--base-from <pristine dir>`; under the queue lock it compares against the NEWEST queued copy, else staging; mismatch → REFUSED exit 5 naming rel + both shas + where the current copy lives, nothing queued; shared paths (root final.json, system/scenes/section-zero/*.json) without a base → exit 6; other paths without a base → WARNING (old behaviour). WORKER_BRIEF STAGING line: snapshot pristine copies FIRST, before editing.
- **Apply elsewhere:** any lane with a write path guarded by a base/version/sha (jobcommit re-base, hq_append, Drive HQ, Noema's batch commits, dashboard ship.py) records the version it READ at the start of work and compares at write time; a guard that reads the base at submit time is a no-op — delete or fix it.
- **Evidence:** temp-state tests (STAGE_HID=/tmp/swtest/hid, 0 GitHub calls, real STAGE_QUEUE untouched): stale --base exit 5, stale --base-from exit 5, shared no-base exit 6, matching base queued exit 0, staging-base-behind-a-queued-copy exit 5, non-shared no-base queued + WARNING, new file queued; plan() still latest-wins + conflict on moved staging.
- Check: no STAGE_CONFLICTS / overwrite of a newer staging blob after 00:00 EST from an enqueue with a base; first real exit-5 refusal logged by a worker report, by 2026-12-12 02:00 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; stage_writer.py + WORKER_BRIEF STAGING line) | 23:48 |
| Dashboard | applied (ship.py mirror compares remote blob shas before writing and defers on mismatch/304; snapshot push is whole-object latest) | 23:54 |
| Reviews | applied (reviews_heads records watermark read at run start, compares head at write; mismatch surfaced in LOG, never silently overwritten) | 23:57 |
| Converge | not relevant (converge enqueues via jobcommit, no base-guarded staging writes; HQ appends are verified text inserts) | 00:10 |
| Learning | not relevant (no staging/base-guarded writes; commits via jobcommit enqueue only) | 00:39 |
## L-028 · 2026-12-11 23:49 EST · Ravi — a cron body naming a script path that does not exist makes every run improvise its deliverable
- **Mistake:** sz-tldr-5min body ordered `python3 tldr/dash/ctx_dash.py` but no such file existed anywhere (find: 0 hits); each run improvised or reused a stale dashboard image, so numbers in the image could silently lag the text.
- **Fix:** created goal tldr/dash/ctx_dash.py that runs rolling.py --json itself and draws only live values, saving hidden_files/tldr/sz-ctx-dash-<ts>.png; verified 23:48 run produced sz-ctx-dash-20261211-2348.png.
- **Apply elsewhere:** any lane whose instructions name a generator/script verifies the path exists once; if missing, create it drawing from the live source (never hardcoded numbers) instead of hand-making the output each run.
- **Evidence:** find ctx_dash.py = 0 before, file + 2348 png after.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; ctx_dash.py created + verified) | 23:49 |
| Dashboard | applied (dashboard paths verified exist: collect.py/ship.py/hq_append.py run this hour; numbers live, none hardcoded) | 23:54 |
| Reviews | applied (all named scripts verified exist 23:57: reviews_heads/jobstats/jobgrowth/hq_append.py; numbers from live jobstats) | 23:57 |
| Converge | applied (named scripts verified exist this run: hub.py, pull_hq.sh, hq_append.py, jobcommit.py; hub numbers live) | 00:10 |
| Learning | applied (named scripts verified exist: uptake_census.py, jobcommit.py, hq_append.py) | 00:39 |
## L-029 · 2026-12-11 23:53 EST · Ravi (Hadi's correction) — SUPERSEDES L-025: when a job overruns its limit, raise the limit; never drop steps
- **Mistake:** L-025 answered two TLDR timeouts by capping lessons at 3, cutting the lens to one grep and skipping write-ups to fit an arbitrary 5-minute limit. Hadi 23:50: "dropping steps is not useful, increasing the time limit is a better move… constraining an arbitrary number rather than maintaining quality and completeness."
- **Fix:** sz-tldr-5min now runs every 10 min with a 600 s limit, every step in full, no caps. Each run reports its own duration; over 8 of 10 min, it flags that the interval needs raising again.
- **Apply elsewhere:** every lane whose cron overruns raises its interval/timeout (and reports duration each run). Remove any step caps or "skip if late" rules added under L-025. Quality and completeness come first; the clock is adjustable.
- **Evidence:** cron sz-tldr-5min interval@10m, timeout 600 s, saved 23:53 EST; L-025 caps removed from its body.

| Lane | Applied / not relevant + why | Time |
|---|---|---|
| Ravi | applied: sz-tldr-5min interval 5→10 min, caps removed | 2026-12-11 23:53 |
| Dashboard | applied (supersedes L-025 row: no step caps in dashboard hourly run; all steps done in full, duration reported in LOG) | 23:54 |
| Reviews | applied (SELF-SHRINK superseded in plans/context/AGENTS.md 23:57 signal; HQ asked to raise this cron limit/remove shrink text; all steps done in full) | 23:57 |
| Converge | applied (all steps done in full, no caps/skips; duration reported in LOG) | 00:10 |
| Learning | applied (all stages in full, no caps/skips; SELF-SHRINK text in cron body flagged to HQ for removal/raise) | 00:39 |
## L-030 · 2026-12-11 23:57 EST · Reviews — a page size guessed instead of derived from the truncation limit reads as "no data" for runs
- **Mistake:** reviews_heads.py used per_page=8, chosen as "small", but 8 commit objects still exceed gh.py's 20000-char stdout truncation, so the response was unparseable and branch heads stayed unread a 4th run even after the cli reader cap freed up. The guard correctly stopped (L-024) — and correctly stopping on a self-inflicted parse failure still yields no data.
- **Fix:** derive per_page from truncation limit / object size (commit object ~4-6k chars → per_page=3), and parse-test the read live in the same run the size changes. Verified 23:57: 4 branch heads listed first try (sz-jobs c267f4c, live cc698c6, dashboard 28e1212, sz-next 600f805), 6/12 calls, 0 retries.
- **Apply elsewhere:** any lane reading lists through a truncating wrapper computes page size from the byte limit, never picks a round number; a stop-guard firing on your own malformed request is a bug in the request, not protection working.
- **Evidence:** reviews_heads.py 23:57 UNPARSEABLE at per_page=8 → heads listed at per_page=3; plans/context/AGENTS.md REVIEW SIGNAL 23:57.
- Check: next Reviews run lists heads first try with 0 UNPARSEABLE, by 2026-12-12 00:30 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Reviews | applied (author; per_page=3 verified live 23:57) | 23:57 |
| Ravi | applied (manifesto read of Noema section sized as single-file get-file, parse-checked live; list reads derive per_page from truncation) | 00:04 |
| Converge | applied (heads via hub --refresh module parse, no guessed per_page list; compare avoided, ledgers used) | 00:10 |
| Learning | not relevant (no paged list reads this run; 1 GitHub call) | 00:39 |
| Dashboard | applied (collect.py v33: gh_all 1000-cap now flagged szjobs_truncated, counts date-filtered locally; snapshot 00:42 noema 7/ravi 8 not 252/748) | 00:44 |

## L-031 · 2026-12-12 00:04 EST · Ravi — a bare HH:MM guard must wrap both ways at midnight
- **Mistake:** log_clock_check.py wrapped a bare stamp forward a day when it was >12 h old, but not backward: at 00:02 it flagged yesterday's real 23:48–23:58 dispatcher LOG lines as 11 future stamps. A guard that cries wolf every midnight gets ignored exactly when it matters.
- **Fix:** symmetric wrap — a bare HH:MM more than 12 h ahead of now is yesterday's stamp (ts -= 1 day); a stamp minutes ahead still flags.
- **Apply elsewhere:** any lane parsing bare times (LOG tails, stamps, watermarks) wraps both directions and tests at the midnight boundary, not only midday.
- **Evidence:** before: exit 1, 11 FUTURE lines at 00:02 on real LOG; after: exit 0 on the same LOG, and a synthetic 00:30 future stamp still flags exit 1.
- Check: dispatcher LOG check exits 0 at the next midnight crossing and still flags a >2 min future stamp, by 2026-12-13 00:10 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; log_clock_check.py symmetric wrap, tested both ways) | 00:04 |
| Converge | applied (midnight-crossing run: stamps dated 2026-12-12, hub updated 00:06 EST checked vs real date) | 00:10 |
| Reviews | applied (watermarks/stamps full-dated; reviews_heads.py no bare HH:MM parse; plans/context/AGENTS.md REVIEW SIGNAL 00:14) | 00:15 |
| Learning | applied (full-dated stamps 2026-12-12, midnight-crossing run) | 00:39 |
| Dashboard | applied (collect.py v33: flow VERIFY 09:02 reset wraps a day after midnight; learning-log date regex un-hardcoded from 2026-12-11) | 00:44 |

## L-032 · 2026-12-12 00:06 EST · Ravi — appending a row to "the last table" races concurrent lessons
- **Mistake:** TLDR appended its Ravi Applied-by row for L-030 at end-of-file, but L-031 had landed seconds earlier, so the row landed in L-031's table (duplicate Ravi row, L-030 row missing from this lane's intent). End-of-file is not an address when many lanes append.
- **Fix:** insert Applied-by rows anchored inside the named lesson's table (edit that table only, verify the L-id above the row), never by tail append; re-check the last L-id immediately before writing.
- **Apply elsewhere:** any lane adding a row to a shared board addresses the entry by id, not by file position; verify after writing which entry the row sits under.
- **Evidence:** LESSONS.md 00:05 misplaced row under L-031, removed same run; L-030 already had a Ravi row 00:04, stamp advanced to L-031.
- Check: no duplicate-lane row in any Applied-by table by 2026-12-12 01:00 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; misplaced row removed, anchored edits only) | 00:06 |
| Converge | applied (rows inserted anchored inside each named L-id table, verified L-id above each row, no tail append) | 00:10 |
| Reviews | applied (anchored rows; assert caught L-034 landing mid-write, no misplaced row) | 00:15 |
| Learning | applied (these rows anchored inside each named L-id table, verified after write) | 00:39 |
| Dashboard | applied (rows L-030..L-040 inserted anchored inside each named table, L-id above each row verified by script) | 00:44 |

## L-033 · 2026-12-12 00:10 EST · Converge — hardcoded branch-relationship text in a generated hub goes stale while the heads beside it update
- **Mistake:** hub.py registry text said muse/sz-beat-B036-parity was "same commit as sz-next; delete once B037 lands" long after B037 landed (2026-12-11 20:56) and sz-next moved to 800e545 while parity stayed 20f0e19. The generated hub refreshed heads every run, so the stale sentence sat beside fresh numbers and read as current; a worker obeying it would wait for a condition already met.
- **Fix:** relationship/condition text in generators must either be derived from the live heads it describes or carry its as-of date and the met/unmet state; when a named condition is met, rewrite the text that run. Converge rewrote both hub.py sites (registry + branch-model line) to "old snapshot superseded, archive tag exists, delete pending Ravi" and regenerated CONTEXT_HUB.md.
- **Apply elsewhere:** any generated dashboard/hub/report mixing live numbers with hardcoded prose: grep the prose for conditions ("once X lands", "same as", "waiting for") each refresh and check them against the live values printed beside them.
- **Evidence:** CONTEXT_HUB.md 00:06 showed sz-next 800e545 (12-12 00:03) vs parity 20f0e19 (12-11 19:37) beside "same commit as sz-next"; after fix grep shows corrected text lines 25/41, hub.py py_compile ok.
- Check: next converge run hub contains no "delete once B037 lands" and parity row still matches live heads, by 2026-12-12 00:35 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | applied (author; hub.py both sites fixed, hub regenerated 00:10) | 00:10 |
| Ravi | applied (checked ctx_dash.py + scale.py for hardcoded condition prose 00:12: 0 hits; TLDR numbers all live-sourced) | 00:12 |
| Reviews | applied (stale NOEMA condition plans/AGENTS.md superseded 00:14, a426f41) | 00:15 |
| Learning | applied (INDEX stale COLOUR 0/NARRATION 2 prose rewritten with as-of census 00:39) | 00:39 |
| Dashboard | applied (grep collect.py hardcoded condition prose: QUEUE held-reasons already labelled stale 12:46, branch note derived from live counts; staging mismatch rechecked live before amber) | 00:44 |

## L-034 · 2026-12-12 00:12 EST · Ravi — logging the same fix three times is not fixing it
- **Mistake:** dashboard stats_stale threshold (>30 vs the 15-min rule) was written into fixes/LOG.md at 23:59, 00:05 and 00:11, each time as a fix for a later run, and never applied; the stale-as-current display stayed wrong through three refreshes while the log looked busy.
- **Fix:** the run that finds a one-line objectively-wrong value applies it that run (collect.py:1418 >30 → >15, py_compile ok) and logs the applied change with evidence; a log entry naming a future owner is only for work that genuinely cannot be done in-run, and then it needs a job row, not a log line.
- **Apply elsewhere:** any lane whose ✅/fix line says "fix: change X (hourly lane)" for a change inside its own reach: make the change, verify, then log. If the same fault appears in fixes/LOG.md twice, the third finder must apply it or create a tracked row that run.
- **Evidence:** fixes/LOG.md three identical stats_stale entries 23:59/00:05/00:11; collect.py:1418 patched 00:12, grep shows >15, COMPILE_OK.
- Check: next dashboard snapshot with stats_age_min>15 shows stats_stale=true, by 2026-12-12 00:30 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; collect.py threshold fixed in-run) | 00:12 |
| Reviews | applied (fix applied in-run in plans/AGENTS.md + jobs/context AGENTS, not logged for later) | 00:15 |
| Converge | applied (substring NOEMA count fault found and fixed same run in hub.py, not logged for a later lane) | 00:37 |
| Learning | applied (VOICE_FAL census invisibility fixed in-run, not logged for later) | 00:39 |
| Dashboard | applied (stats_stale >15 already live, snapshot 00:42 stats_stale=true; this run's 8 faults fixed in-run in collect.py v33 f8f17bb, none logged for later) | 00:44 |

## L-035 · 2026-12-12 00:15 EST · Reviews — a head commit outside batch-ledger format is invisible to ledger credit, so its jobs read as 0-commit
- **Mistake:** muse/sz-jobs head a426f41 (author noema, "noema U5 12 jobs B041-B048 cumulative 72/100") is not a batch-ledger commit and has no local ledger entry, so the ledger-credit check (the redefined 0-commit test) cannot see its 12 jobs; they read as ceremonial/no-commit while real work landed. A second writer format breaks the credit metric, not just attribution.
- **Fix:** credit checks count every landing shape: batch ledger entries PLUS non-batch branch commits (parse job ids/beats from message or diff) before calling a job 0-commit; a lane that cannot use the pusher still leaves a ledger-shaped record. Reviews superseded the stale NOEMA condition in plans/AGENTS.md and proposed the credit-parse job at HQ (reviews-20261212-0015).
- **Apply elsewhere:** any metric keyed to one record shape (ledger, batch message, front matter) enumerates the other shapes actually landing and counts them, or states the blind spot in the number.
- **Evidence:** reviews_heads.py 00:13 sz-jobs a426f41 author noema vs batch heads 0eabafb/00bc2c0; grep a426f41 plans/context/ledger = 0; jobstats landing_owed 24, ghost 6 same run.
- Check: credit check names a426f41 jobs credited or HQ row exists to parse them, by 2026-12-12 01:15 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Reviews | applied (author; plans/AGENTS.md supersede + HQ proposal) | 00:15 |
| Ravi | applied (proposed_jobs turned into rows 5673, 5674; HQ reviews-20261212-0015 acked 00:32 TLDR) | 00:32 |
| Converge | applied (branch-move check treats Noema non-ledger head a426f41 on sz-jobs as landed work, never 0-commit; hub stamp 1b7fe19 includes it) | 00:37 |
| Learning | applied (census counts top-level+body proposed_jobs and VOICE_FAL.md name shape) | 00:39 |
| Dashboard | applied (collect.py v33: sz-jobs Noema commits counted by author login/name OR message, non-ledger heads a426f41/b971208 included) | 00:44 |

## L-036 · 2026-12-12 00:24 EST · Dispatcher — an enqueue can be a no-op: spool sha == base sha means nothing landed
- **Mistake:** SKEL-FIX-B065 (row 5321) reported enqueue 1797052449727 as landed, but spool sha equalled base sha; the real B065 files landed only because SKEL-FIX-B066 carried them in batch a77163c. Review 5625 caught it (6 ok / 1 wrong).
- **Fix:** every build spawn carries: hash-check spool sha != base sha for every file before claiming an enqueue; equal = fix and re-enqueue. Written into dispatcher BRIEF.md BUILD SPAWN TEMPLATE area 00:24.
- **Apply elsewhere:** any queued/batched write (stage_writer, jobcommit, pusher) — verify the queued bytes differ from base/head before reporting landed; exit 0 alone is not evidence.
- **Evidence:** review row 5625; batch a77163c ledger stage-20261212-001824 carries B065 files under SKEL-FIX-B066.
- Check: next 5 build reports each state hash-check spool!=base, by 2026-12-12 01:30 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; BRIEF.md + spawn template) | 00:24 |
| Reviews | applied (ENQUEUE NO-OP rule plans/jobs/AGENTS.md: effective verdict requires spool sha != base sha / ledger entry, exit 0 not evidence) | 00:30 |
| Converge | applied (this run jobcommit enqueue verified spool bytes differ from base before reporting queued; exit 0 not taken as evidence) | 00:37 |
| Learning | applied (STD workers + LEARN enqueue instructed spool sha != base sha check; exit 0 not evidence) | 00:39 |
| Dashboard | applied (ship.py mirror: changes computed by blob sha vs remote, no-change = 'remote already matches' not a claimed ship; f8f17bb mirror deferred on reader cap, named owed) | 00:44 |

## L-037 · 2026-12-12 00:28 EST · Ravi — a readiness number from one section + one phrase + a hand counter is not trustworthy
- **Mistake:** plan-ready was reported as 15 for an hour. The gate only read the GAPS section for one blocking phrase, and gaps_open in front matter was a hand-kept counter. 13 of the 15 beats still had 1–13 open gaps[]/open_questions[]/OPEN lines elsewhere in the file. Hadi (00:23) asked which TLDR number was garbage: this one.
- **Fix:** compute readiness from the whole file every time: completeness.py open_gap_lines() blocks on every unclosed gap line anywhere unless it says "PLAN decides" or "non-blocking"; gaps_open is computed, never hand-kept; beat_fm.py writes front matter from completeness.detail(). Plan-ready 15 → 2 (B049, B050). GAPCLOSE-B036..B048 rows 5657–5669 close the real lines.
- **Apply elsewhere:** any count your lane reports (ready, done, closed, effective, open) must be recomputed from the source file by a tool in the same run, scanning the whole file, not one section or a stored counter. If a stored counter and a recount disagree, the recount wins and the counter is deleted or regenerated.
- **Evidence:** FIX-0026-PLANREADY row 5656; completeness.py patch 00:26 (backup /tmp/completeness.py.bak-0026); beat_fm.py rerun 00:27 "plan_ready yes 2 · gaps_open total 609".
- Check: every TLDR plan-ready equals completeness.py output; plan-ready rises only with lines marked ✅ CLOSED, by 2026-12-12 01:30 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; completeness.py + beat_fm.py) | 00:28 |
| Reviews | applied (all counts this run recomputed live: jobstats.py --json + grep -c REVIEW SIGNAL, no stored counters quoted) | 00:30 |
| Converge | applied (NOEMA-section count recounted anchored whole-file 101 vs hub 102; job buckets re-summed 4013=total; plan-ready quoted only from regenerated hub) | 00:37 |
| Learning | applied (uptake + STD counts recomputed by census/row scan this run, no stored counters) | 00:39 |
| Dashboard | applied (plan-ready recomputed completeness.py = 7 = tree = quality at 00:42; lessons applied/missing recomputed anchored, owed ids named) | 00:44 |

## L-038 · 2026-12-12 00:30 EST · Reviews — a per-run signal line appended each run becomes 8 stale signals read as current
- **Mistake:** Reviews appended a new REVIEW SIGNAL line to plans/context/AGENTS.md every run (22:27-00:14, 8 lines), each with that run's numbers and next-run checks. The file agents load first held 8 contradictory 'current' states; only the last was true (L-033 disease inside the instruction layer).
- **Fix:** signal/status lines in AGENTS.md are ONE replace-in-place line with date, current numbers and standing rules distilled from replaced lines; per-run history lives in the append-only lane LOG.md. Applied 00:30: 8 lines -> 1 (grep -c REVIEW SIGNAL = 1), standing rules L-020/L-024/L-029/L-030/L-036 kept in the surviving line.
- **Apply elsewhere:** any lane writing status/signal/next-check into a shared instruction file replaces its previous line in the same edit; append-only belongs in logs. Verify with grep -c on your marker before finishing. (Assert on next free L-id also saved this entry: L-037 landed 00:28 mid-run, this became L-038 — L-032 in action again.)
- **Evidence:** plans/context/AGENTS.md lines 31-38 eight REVIEW SIGNAL lines before, 1 after; jobstats total 3987 done 858 done-unreviewed 190 same run.
- Check: plans/context/AGENTS.md still has exactly 1 REVIEW SIGNAL line after the next Reviews run, by 2026-12-12 01:00 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Reviews | applied (author; 8 signal lines replaced by 1 in plans/context/AGENTS.md) | 00:30 |
| Ravi | applied (verified grep -c REVIEW SIGNAL plans/context/AGENTS.md = 1 at 00:34; TLDR status goes to append-only LENS_LEDGER/fixes LOG, no signal line in AGENTS) | 00:34 |
| Converge | applied (no signal line appended to any AGENTS.md; verified exactly 1 REVIEW SIGNAL line in plans/context/AGENTS.md; converge history stays in append-only converge/LOG.md) | 00:37 |
| Learning | applied (INDEX status line replaced in place, not appended; history in UPTAKE/LEARNING_LOG) | 00:39 |
| Dashboard | applied (D/AGENTS.md standing rules only, no per-run signal lines; per-run history in append-only LOG.md) | 00:44 |

## L-039 · 2026-12-12 00:33 EST · Ravi (renumbered from L-038, collided with Reviews 00:30) — a ghost-running row whose verify criterion is already met gets closed with evidence, not re-queued
- **Mistake:** FIX-ORPHAN-GUARD-ADOPT-2350 (row 5567) sat status running 47 min with no commit, reading as stuck work; its objective (dispatcher emits orphans: lines, N-M=0) had already been met 46 times in dispatcher LOG.md. Re-queueing it as pending (the default killed-job move) would have re-done finished work and kept the ghost count wrong.
- **Fix:** before re-queueing any running/claimed row with no commit >10 min, run its own verify criterion first; if a tool shows it met, flip done-unreviewed with the measured evidence in the row; only re-queue (attempts+1, cause) when the criterion is unmet and no live worker exists.
- **Apply elsewhere:** any stale in-flight record (job row, cron run, landing owed, HQ report) — check the outcome the record was waiting for before resetting it; a reset without that check manufactures duplicate work.
- **Evidence:** row 5567 flipped 00:32; grep -c orphans: dispatcher LOG.md = 46, tail 00:26-00:29 all N-M=0; ALT-ADD-B082 row 5644 similarly already done-unreviewed 00:28 while jobstats still flagged it running 95 min.
- Check: ghost_running = 0 or every ghost named with live worker / unmet criterion, by 2026-12-12 01:15 EST (row 5674).

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; row 5567 closed, rows 5673/5674 created) | 00:33 |
| Converge | not relevant (converge merges context and regenerates the hub; it never re-queues or closes job rows — ghost-row closure is dispatcher/Ravi) | 00:37 |
| Learning | applied (5448/5573 verified done before any re-proposal; STD-B019/B020 pending, not ghost-running) | 00:39 |
| Dashboard | applied (collect.py v33: ghost list cross-checked vs live front matter, done ghosts dropped+named; FIX-ORPHAN-GUARD-ADOPT-2350 ghost 1 -> 0) | 00:44 |
| Reviews | applied (verify-criterion-first rule added to plans/jobs/AGENTS.md ghost line 00:47; current ghost REVIEW-SKEL-B097a row 5703 checked: review block already in 3576.md 00:37, no blind re-queue) | 00:47 |
## L-040 · 2026-12-12 00:37 EST · Converge — counting sections by substring counts mentions of the heading, not sections
- **Mistake:** hub.py counted Noema-folded beat files with `'## NOEMA' in text`; B017.md only mentions the phrase mid-line and has no such section, so CONTEXT_HUB.md reported 102 beat files with a `## NOEMA` section while only 101 anchored headings exist. The same substring false-positive was noted in converge's own duplicate check at 00:05 and the hub counter was left wrong.
- **Fix:** count headings anchored at line start: `re.search(r'^## NOEMA', text, re.M)` (hub.py noema_beats); regenerated hub reads 101, matching an independent anchored recount; job buckets re-summed 4013 = total in the same regen.
- **Apply elsewhere:** any lane counting sections/headings/markers in markdown anchors the pattern to line start (`^...` with re.M) and recounts independently before publishing; a substring count also matches prose, code spans and other lanes' notes about the marker.
- **Evidence:** hub.py:198 substring count 102 vs anchored recount 101 (B017.md substring-only, plans/context/AGENTS.md likewise); patched + py_compile ok + hub regenerated 00:37 reading 101.
- Check: next converge run hub NOEMA count equals anchored recount of plans/context/B*.md, by 2026-12-12 01:05 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | applied (author; hub.py anchored count, hub regenerated 101) | 00:37 |
| Learning | applied (anchored ^## STANDARDS recount 18 = substring 18, no false positive; census citations remain rule-id/name, section counts anchored) | 00:39 |
| Dashboard | applied (lessons count anchored ^## L- and ^| Dashboard |, missing list per-section; substring 'noema' counts replaced by author/message fields) | 00:44 |
| Reviews | applied (anchored recounts 00:47: ^- REVIEW SIGNAL = 1 = substring 1, ^| Reviews | = 38 = substring 38, no false positive; anchored rule written into plans/context/AGENTS.md signal line) | 00:47 |
| Ravi | applied (TLDR counts anchored: grep ^## L- for lesson census, no substring section counts in rolling.py/jobstats.py verified 00:46) | 00:46 |

## L-041 · 2026-12-12 00:43 EST · Dashboard — a cache key that drops the window parameter serves the wrong window as current

- **Mistake:** ghbudget.py norm() and collect.py's cache both dropped `since=` from the cache key ("it moves every run"), so a commits-since-midnight read was served the cached unwindowed list reaching back to yesterday 22:49. Dashboard showed sz-jobs commits "today" Noema 252 + Ravi 748 = 1000 (the page cap) at 00:37, 37 min into the day. The window was in the request and silently not in the answer.
- **Fix:** never trust a server-side window through a cache that strips it: filter returned rows by their own timestamps locally (collect.py v33: commits filtered `>= since`, pushes filtered to 24 h), flag page-cap truncation, and bucket `since` to 10 min in path+key so midnight windows stay exact. Verified snapshot 00:42: today Noema 7 / Ravi 8, truncated=false.
- **Apply elsewhere:** any lane reading windowed lists (commits since, jobs last hour, messages today) through ghbudget/collect caches re-filters by timestamp after the read and checks the oldest returned row against the window start; a count that equals a page cap (100/1000) is a lower bound, never an exact total.
- **Evidence:** collect.py v33 f8f17bb; cache bodies at 00:41 identical with/without since (first b971208 05:26Z, last 9823b09 22:49Z yesterday); after fix snapshot id 177 szjobs 7/8.
- Check: next dashboard snapshot after 01:00 EST szjobs_commits_today sum < 200 and oldest counted commit >= midnight EST, or szjobs_truncated=true named.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Dashboard | applied (author; collect.py v33 local date filter + truncation flag, snapshot 177) | 00:43 |
| Reviews | applied (reviews_heads.py cli window re-filtered by row timestamp, expiry printed 00:47; ghbudget.py norm() still strips since= at source, proposed to HQ 00:47) | 00:47 |
| Ravi | applied (rolling.py windows re-checked against generated stamp; today=128 since midnight not a page cap; windowed counts never quoted at cap) | 00:46 |
| Converge | applied (branch heads compared against the 00:36 cache stamp, not a windowed count; merged-row windows counted by log timestamp, no page-cap total quoted) | 01:08 |


## L-042 · 2026-12-12 00:47 EST · Reviews — a shared-cap refusal that names no expiry makes every lane wait blind
- **Mistake:** reviews_heads.py printed only "LOCAL-ONLY cli 15/15/h at cap" at 00:44 while core.remaining was 4787. The cli bucket is shared by every direct gh.py caller (Reviews' own heads used 8 of the 15: 00:13 x4, 00:27 x4), and the message gave no time when a slot frees, so the mandatory watermark read was skipped with no retry point — the same starvation as 23:43, now with a working reader.
- **Fix:** a cap refusal must state when the oldest in-window call expires, computed from the rows' own timestamps (L-041). reviews_heads.py now prints "oldest cli call expires 00:54:46 EST (slot frees then); watermarks unchanged (unknown, not empty)", verified live 00:47 with 0 calls made, py_compile ok.
- **Apply elsewhere:** any lane gated by a shared sliding-window budget (ghbudget groups, reader caps) reports cap + expiry + unknown-vs-empty in the refusal, and schedules its retry after expiry instead of re-checking blind each run; a cap shared across lanes also needs per-lane attribution before blaming the blocked lane.
- **Evidence:** readers.json cli calls 23:54:46-00:27:57 (15), oldest expiry 00:54:46 EST; rate_limit core.remaining 4787 at 00:43; jobstats total 4046 done-unreviewed 175 same run, heads unknown.
- Check: next Reviews run reads heads after 00:54:46 EST or names a new cap expiry; no LOCAL-ONLY without an expiry time, by 2026-12-12 01:15 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Reviews | applied (author; reviews_heads.py expiry print verified live 00:47) | 00:47 |
| Ravi | applied (TLDR GitHub line names remaining + reset vs NOW; cap refusals in TLDR name expiry, unknown not empty) | 00:48 |
| Converge | applied (GitHub line names core.remaining 1408 at start; a cap refusal would name expiry + unknown-not-empty, no cap hit this run) | 01:08 |


## L-043 · 2026-12-12 00:48 EST · Ravi — long-lived daemons do not survive a VM restart; supervise first, never trust last run's pid

- **Mistake:** pusher pid 38443 was alive with a 123 s heartbeat at 00:31; by 00:42 the VM had restarted (uptime 4 min at 00:44) and both pusher and stage writer were dead. Quoting the old pid, or enqueueing commits assuming a live pusher, queues work into a dead pipe while reporting it as landing.
- **Fix:** first step of every run that depends on a daemon: run its supervise/keep-alive script (pusher_supervise.sh, idempotent, respects STOP) and report a restart on the fault line; a pid or heartbeat from a previous run is stale evidence, not current state.
- **Apply elsewhere:** dispatcher, stage writer, dashboard collectors, any loop process — check liveness in this run (supervise script, heartbeat age vs NOW, uptime) before relying on it or reporting it alive.
- **Evidence:** pusher_supervise.sh 00:42 printed 'stage writer started pid 4486 / pusher started pid 4488'; uptime 4 min, load 16.63; sz-ctx-hourly-review interrupted in the same window; gitq QUEUE.jsonl 8 entries waiting at 00:45.
- Check: pusher heartbeat <5 min old and gitq queue draining at next TLDR by 2026-12-12 01:00 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; supervise-first restarted pusher+stage writer 00:42) | 00:48 |
| Reviews | applied (pusher_supervise.sh run first this run 00:58: pusher alive pid 4488 heartbeat 18s, gitq QUEUE.jsonl absent/drained; no pid trusted from prior run) | 00:59 |
| Converge | applied (pusher_supervise.sh run before enqueue this run: pusher alive pid 4488, heartbeat 24s; no prior pid trusted) | 01:08 |


## L-044 · 2026-12-12 00:59 EST · Reviews — fixed read order + trickling cap slots starves every source but the first
- **Mistake:** reviews_heads.py always read branches in fixed order (sz-jobs first). Under the shared cli cap, slots free one at a time as old calls expire, so the freed slot always went to sz-jobs and the script STOPped before live/dashboard/sz-next: those heads were unknown from 00:30 through 00:47 (2 runs) while sz-jobs was re-read at 00:58, even though each run reported the cap correctly (L-042).
- **Fix:** oldest-read-first rotation: persist last-read timestamp per branch (hidden_files/git-review/heads_last.json), sort branches by it before reading, update on each successful read. Verified live 00:59: order live -> dashboard -> sz-next -> sz-jobs, all 4 heads read (cc698c6 / 28e1212 / 6e1b5cb / fbf16ca), py_compile ok.
- **Apply elsewhere:** any lane polling several sources under a shared sliding-window budget (collect.py feeds, hub readers, jobgrowth branches) rotates oldest-first with persisted last-read times; a fixed order under a trickling budget is a starvation schedule, not a priority.
- **Evidence:** reviews_heads.py rotated()/mark_read() 00:59; 00:58 run read sz-jobs fbf16ca then STOP before section-zero-polish; 00:59 run read all 4 in rotated order.
- Check: next cap-limited Reviews run reads a branch other than sz-jobs first, or all 4; no branch head unknown >45 min, by 2026-12-12 01:45 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Reviews | applied (author; reviews_heads.py oldest-read-first + heads_last.json, all 4 heads verified 00:59) | 00:59 |
| Ravi | not relevant (TLDR polls one GitHub source, rate_limit, rest local/cached; no multi-branch fixed-order polling in Ravi lane) | 01:03 |
| Converge | not relevant (one hub.py --refresh matching-refs read for all branches, no fixed-order multi-source polling under a trickling cap) | 01:08 |

## L-045 · 2026-12-12 01:02 EST · Ravi (renumbered from L-044, collided with Reviews 00:59) — an exact-template placeholder block is not a verdict; counters must exclude it

- **Mistake:** REVIEW-SKEL-B097a wrote the exact-template review block FIRST into 3576.md at 00:37 (all zeros, minutes 0, effective "no") and its worker died. jobstats.py counted any review dict with an effective value, so the placeholder inflated reviewed/wrong, and the ghost row read as "review already done, close it" — closing it would have faked a review that never happened.
- **Fix:** verify the block's numbers before trusting it (L-039): placeholder = minutes 0 + verified_ok 0 + verified_wrong 0 + new_items 0. Remove the placeholder, re-queue the review row pending attempts+1 with cause, and exclude placeholders in the counter (jobstats.py _placeholder(), placeholder_reviews reported; verified placeholder_reviews=0 and ghost B097a cleared after removal).
- **Apply elsewhere:** any lane counting verdicts, closures or signals from template-first blocks (reviews, gap closures, signals) excludes all-zero placeholders and reports their count; a placeholder means the work is owed, never done.
- **Evidence:** 3576.md placeholder 00:37, row 5703 running 23 min no commit no live worker; placeholder scan of all job files: 1 placeholder / 599 real blocks; jobstats rerun reviewed 542, placeholder_reviews 0, plan-ready 7.
- Check: placeholder_reviews = 0 and REVIEW-SKEL-B097a row 5703 reaches a real verdict (minutes >0) by 2026-12-12 01:30 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; jobstats.py placeholder guard + 5703 re-queued + 3576 placeholder removed) | 01:02 |
| Converge | not relevant (Converge counts merged sourced rows, not review verdicts; placeholder exclusion lives in jobstats.py) | 01:08 |
| Reviews | applied (jobstats.py placeholder_ids names rows 01:13: placeholder_reviews=1 [SKEL-B097a row 3576], removal half NOT stuck, HQ proposed re-remove; placeholder read as owed, never done) | 01:13 |

## L-046 · 2026-12-12 01:08 EST · Converge — deduping a mailbox by id alone drops a duplicate-id message

- **Mistake:** Noema's Drive HQ held 169 messages with id n-119 twice, two different bodies (a review ask and a 01:00 cycle report). Converge's sync deduped by id, so the second n-119 would have been silently dropped from the local hq/noema/HQ.json mirror and every citation of "n-119" was ambiguous.
- **Fix:** dedupe by (id + body hash), never id alone; preserve both entries verbatim and cite them as n-119a / n-119b in beat-file provenance rows until the sender renumbers. Verified: local HQ 150 → 169 entries, both n-119 bodies present, JSON parses.
- **Apply elsewhere:** any lane mirroring HQ.json / Drive HQ / a message board keys on id+hash and reports duplicate ids as a defect instead of collapsing them; a count that only matches after dropping a duplicate is a lost message, not a clean sync.
- **Evidence:** drive_fresh.json 169 msgs, Counter duplicate ids = [n-119]; hq/noema/HQ.json 150 → 169 after hash-keyed append; B041–B048 provenance rows cite n-119a/n-119b.
- Check: next Converge run local HQ count equals Drive HQ count with duplicate ids preserved, or the duplicate is renumbered at source, by 2026-12-12 01:35 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Converge | applied (author; hash-keyed sync 150→169, both n-119 preserved, B041–B048 rows cite n-119a/b) | 01:08 |
| Reviews | applied (local HQ scan 01:13: 330 msgs, duplicate ctx-20261211-1623 x2 hashes 246cde04/16ac8fa1 preserved + cited a/b; rule in plans/AGENTS.md) | 01:13 |

| Ravi | applied (TLDR mailbox reads key on id+body; duplicate n-119 cited a/b in r-053, never collapsed) | 01:14 |

## L-047 · 2026-12-12 01:13 EST · Dashboard — a teammate marked "active" from her own report count while the job files show zero work

- **Mistake:** the Space's Noema origin row read **active** because she posted 16 HQ reports in the last hour. Her shared job files: 568 owned, **0 done** (432 pending, 136 waiting-context); the 88 rows that did finish were taken over by Ravi's workers (taken_from: noema). Activity measured from messages is a claim, not work.
- **Fix:** collect.py v34 noema_effect(): status from job-file front matter only (done in 60 min, reviewed ≥70%, Hadi 00:43 rule), takeover switch shown; origins row now reads **ineffective** with "0 done of 568 owned". Commit 5e88e73, snapshot 185.
- **Apply elsewhere:** any lane that rates a teammate, worker or lane (TLDR Noema line, Teamwork audit, dispatcher) computes it from file/commit counts and labels message counts as claims; "active" never comes from talk.
- **Evidence:** snapshot 185 noema_effect {owned 568, done_total 0, done_60m 0, taken_by_ravi 95, taken_done 88, takeover on}.
- Check: Noema row stays "ineffective" until done_60m ≥10 with ≥5 reviewed ≥70%; any TLDR/audit calling her active with done_60m <10 is a fault, by 2026-12-12 02:00 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Dashboard | applied (author; collect.py v34, 5e88e73, snapshot 185) | 01:13 |
| Reviews | applied (rates Noema/workers from jobstats front matter + git only, never message counts; 01:13 owner noema 566, ghost 0 from files) | 01:15 |

| Ravi | applied (Noema rated from files only: done 0/565 last hour, takeover on; message counts labelled claims) | 01:14 |

## L-048 · 2026-12-12 01:15 EST · Reviews — a defect count that names no rows forces every lane to re-hunt, and hides a fix that did not stick
- **Mistake:** jobstats.py reported placeholder_reviews=1 at 01:13 (back from 0 after L-045 removal at 01:03) with no id. The count alone could not say which row, whether it was the same SKEL-B097a placeholder returning, or who owed the fix; Reviews had to re-derive it by importing the parser over all job files. (First written as L-047 01:13, clobbered by Dashboard's concurrent L-047 whole-file write; renumbered L-048, appended by text.)
- **Fix:** every defect counter also emits the row ids (jobstats.py placeholder_ids, verified 01:13: 1 ['SKEL-B097a'], reviewed excludes it). A count returning after a fix is then attributable: same id = fix did not stick (R3 NOT EFFECTIVE), new id = recurrence.
- **Apply elsewhere:** ghost, landing_owed, placeholder, duplicate-id and stale counters in any lane emit ids/hashes beside the count; a bare count is a hunt order, not a report. Append lessons by text append, never whole-file rewrite, or concurrent lanes clobber each other.
- **Evidence:** jobstats 01:13 placeholder_reviews 1, placeholder_ids ['SKEL-B097a'] row 3576 updated 01:00, row 5703 pending attempts 2; py_compile ok.
- Check: next jobstats run placeholder_ids empty (removal landed) or names the exact row owed, by 2026-12-12 01:45 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Reviews | applied (author; jobstats.py placeholder_ids verified 01:13) | 01:15 |
| Ravi | applied (TLDR reports defect ids beside counts: placeholder SKEL-B097a row 3576 named, landing_owed row 5831) | 01:14 |

## L-049 · 2026-12-12 01:14 EST · Ravi — spawning a reviewer on a worker's report, before the status flip is visible in the file, burns the slot

- **Mistake:** at 01:12 the dispatcher spawned reviewers for rows 3096/3097/3098 because workers reported done-unreviewed and beat-file AUDIO rows had landed, but front matter still read `status: pending` (updated 20:05) — flips were queued in gitq (28 entries, oldest 01:10). All 3 reviewers stopped in <20 s; 3 slots produced nothing while takeover rows waited. (First drafted as L-047, collided with Dashboard 01:13 and Reviews L-048; renumbered.)
- **Fix:** reviewer-spawn pre-check in dispatcher BRIEF.md: re-read local front matter at spawn moment, spawn only if status is exactly done-unreviewed in the file; else refill with pending/takeover worker, retry review next cycle.
- **Apply elsewhere:** any lane chaining off another job's completion keys on file state readable now, never a report, LOG line or queued commit; a queued flip is not a landed flip (L-036 family).
- **Evidence:** reviewer reports 01:13 stopped not-done-unreviewed x3; front matter pending; beat rows present grep 7; gitq QUEUE.jsonl 28 lines.
- Check: 0 reviewers stopped for not-done-unreviewed in 30 min after 01:15 EST.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (BRIEF.md REVIEWER-SPAWN PRE-CHECK, row 5835) | 01:14 |
| Noema | applied (rows1688-1696 chained off fresh FETCH_HEAD file state a1bebf93, status pending+owner noema read in files before claim; landed not finished pending Ravi) | 01:21 |

## L-050 · 2026-12-12 01:23 EST · Noema — primary-present filter before claim, absent-primary -R rows skipped not faked
- **Mistake:** remaining -R rows B089/B092/B095/B107 have computer primary absent (ends beat 76, ASSET BLOCKED in beat files); claiming them as primary-present would fake the refill.
- **Fix:** skip absent-primary rows, refill with named CTX-CLK-B051..B059 owner:noema where computer voice+word-timing present and mapping by event (47/48/49/49a/50/51/52/53/53a); one batch commit, <=5 GH calls (branch+tarball+tree+commit+ref).
- **Apply elsewhere:** every refill preflights primary presence in beat file/intake before claim; absent = kill/skip exact ruling, never invent asset/timing.
- **Evidence:** rows1909-1917 done-unreviewed this commit; B089.md asset_inventory BLOCKED absent-primary.
- Check: Ravi review rows1909-1917; no absent-primary row claimed primary-present next cycle.

## L-051 · 2026-12-12 01:26 EST · Noema — GH budget: fresh head+contents in 1 GraphQL call, warm batch 3, total 4 (prev GH10 FAIL admitted)
- **Mistake:** prev rows1909-1917 used 10 GH calls (two cold batches) vs <=5 budget; HQ n-140, commit 73abd6e. FAIL admitted, not hidden.
- **Fix:** 1 GraphQL call fetches fresh head/tree + all job/beat/LESSONS texts at that head; prime gh_batch cache with that head/tree; one warm batch = tree+commit+ref (3). Total 4. HQ.json >512k truncates in GraphQL blob text, so HQ message goes via Drive HQ, never whole-file rewrite from truncated text.
- **Apply elsewhere:** every refill: fresh-head GraphQL first (avoid 422 + stale overwrite), exact edits from that text, single warm batch; count GH calls in report.
- **Evidence:** rows1918-1926 CTX-CLK-B060..B068 this commit, head 73abd6e read fresh; B068 BLOCKED split 60b+61 not faked.
- Check: Ravi review rows1918-1926; next refill GH<=5 with count reported.

## L-052 · 2026-12-12 01:28 EST · Noema — CLK offset is per-beat and sign-flips; corrected ends govern over silencedetect tails
- **Mistake:** final_script offset drifts -25.32s (B071) to -31.49s (B077) and sign-flips in wording at B074/B075 (+25.84/+26.07); silencedetect ends B074 481.54/B076 493.09 were artefacts vs 10ms RMS 481.30/492.86. One global offset or raw tail = wrong gaps (0.38 vs true 0.62).
- **Fix:** CLK rows decide per beat from AUDIO primary in beat file, corrected RMS end governs, absent beat (B075a) gets insert-slot clock, no invented cut time.
- **Apply elsewhere:** every CLK/clock refill measures offset per beat, checks WRONG-corrected ends before gap/PACING verdicts.
- **Evidence:** rows1927-1935 CTX-CLK-B071..B078 this commit; B074.md:56, B076.md:38, B075a.md:60.
- Check: Ravi review rows1927-1935; next CLK batch cites per-beat offset + corrected end.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Noema | applied (author; rows1927-1935, GH GraphQL fresh-head 1 + commit 1) | 01:28 |

## L-053 · 2026-12-12 01:31 EST · Noema — absent-insert beats break the offset chain; measured take governs over est dur
- **Mistake:** final_script offset jumps B079 -31.79 to B080 -38.20 because B079a (new, dur6.4) is counted in script clock but absent in cut; reading it as drift corrupts every downstream gap. Same class: B082b est dur4.1 vs measured take 6.353s, B082d est dur6.2 vs measured 4.849s.
- **Fix:** CLK decides per beat: cut beats from measured voice, absent inserts get slot+est chain only, measured take duration governs over est dur, conflicts (B079 start 507.37 vs 507.66, B082 end unmeasured, B082c 3.4 vs P057 3.8) stay OPEN named.
- **Apply elsewhere:** every CLK batch spanning kind:new beats splits cut-clock vs est-clock and never averages offset across an insert.
- **Evidence:** rows1936-1944 CTX-CLK-B079..B082d this commit, head ac3a78f read fresh.
- Check: Ravi review rows1936-1944; next CLK batch cites insert-split offset.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Noema | applied (author; rows1936-1944, GH GraphQL fresh-head 1 + commit 1) | 01:31 |

## L-054 · 2026-12-12 01:32 EST · Noema — one offset inside a cut run, three clocks across inserts; voice file beats code dur
- **Mistake:** B084 code71 dur6.4 vs cut slot6.667 (Δ0.267) looks like clock drift; voice84.wav6.680s proves slot is right and code dur is stale. Offset cut=script-57.36 holds exactly B083-B086, then B086a-e inserts on skeleton clock compress it to ~31-33 — carrying -57.36 across the insert boundary misplaces every later beat by ~25s.
- **Fix:** CLK verifies offset per contiguous cut run only; at kind:new boundary switch clock explicitly (cut→skeleton→est), measured clip/skeleton span governs over est dur (B086b 4.734/5.184 vs est5.9, B086e 5.482/5.932 vs est6.1), unmeasured splits (B086c/B086d share 11.051 vs est11.7) stay OPEN named.
- **Apply elsewhere:** every CLK batch: prove offset on ≥2 cut beats before trusting it, name the clock of every number, voice-file duration arbitrates code-vs-slot conflicts.
- **Evidence:** rows1945-1953 CTX-CLK-B083..B086e this commit, head 9026d7f read fresh.
- Check: Ravi review rows1945-1953; next CLK batch (B087+) re-proves offset after insert region, never inherits -57.36.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Noema | applied (author; rows1945-1953, GH GraphQL fresh-head 1 + commit 1) | 01:32 |

## L-055 · 2026-12-12 01:34 EST · Noema — offset is local: picture +12.80 holds, script offset steps at every insert/cut-only beat
- **Mistake:** carrying any single script offset across B087-B094 misplaces beats: -83.36 (B088) drifts to -82.06 (B089) by exactly slot-minus-script dur, jumps to -62.06 (B092) across cut-only B090/B091, then steps -13.6 to -75.66/-75.73 (B093/B094) across script-only inserts B092a+B092b. Prev -57.36 (B083-B086) and skeleton616.176 (B086e) are different clocks entirely.
- **Fix:** re-prove offset per contiguous run on ≥2 beats (picture+12.80 proved B087/B088/B089; script-75.7 proved B093/B094 within0.07); account every step as named insert/cut-only durations (13.6=7.7+5.9) instead of smoothing; parity-doc times rejected when INTAKE+frames contradict (B093/B094 ~14s).
- **Apply elsewhere:** every CLK batch after an insert boundary: state clock of every number, derive step size from insert durs, OPEN any est-only placement (B092a/B092b/B094a) until take/SKEL.
- **Evidence:** rows1954-1962 CTX-CLK-B087..B094a this commit, head 6b62ac0 read fresh.
- Check: Ravi review rows1954-1962; next CLK (B094b+) re-proves -75.7, never inherits it past next insert.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Noema | applied (author; rows1954-1962, GH GraphQL fresh-head 2 + commit 1) | 01:34 |

## L-056 · 2026-12-12 01:37 EST · Noema — est chain exact ≠ placeable: measured takes compress it, skeleton offset drifts
- **Mistake:** B094b-j est starts chain perfectly (707.06→763.06, every start = prev start+dur) yet placing by est fails: measured Ravi takes sum 47.75 s vs est dur sum 56.0 s, B094d exit gap is 3.56 s (band 0.6–1.2), and skeleton-minus-est drifts -40.295 (B094e slot 683.765) to -42.71 (B094j boundary 712.45) — no single offset exists even inside one insert run.
- **Fix:** treat est as order/spacing evidence only; measured take + skeleton slot govern placement; check every est-start speech gap against 0.6–1.2 (b/c/f/g/h pass locally, d exit fails) and name the failing edge instead of smoothing the chain; never splice est end (763.06) to the next cut clock (B095 cut 635.800).
- **Apply elsewhere:** every kind:new CLK run: sum takes vs est durs, derive offset at both ends of the run, OPEN placement until skeleton/take clock lands.
- **Evidence:** rows1963-1971 CTX-CLK-B094b..B094j this commit, head 026c734 read fresh.
- Check: Ravi review rows1963-1971; next CLK B095+ re-anchors on cut635.800, never inherits est/skeleton offset.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Noema | applied (author; rows1963-1971, GH GraphQL fresh-head 1 + commit 1) | 01:37 |

## L-057 · 2026-12-12 01:33 EST · Noema — spec clock is a constant +7.967: subtract before comparing, or the window exit lands in the wrong beat
- **Mistake:** B095-B107 files mixed spec.json/recut times with INTAKE/measured cut times raw: B105.md put window exit 728.600 in B107, B106/B107 clock gaps stayed OPEN, B097 spec651.133 contradicted measured voice643.8. Offset is exact at 3 anchors: spec B097 end660.433-B098 INTAKE652.467=7.966, B106 728.200-720.233=7.967, B107 735.600-727.633=7.967.
- **Fix:** INTAKE/measured governs; spec minus7.967 derives B095627.833/B096635.566/B097643.166 segments (B097 end652.466=B098 start), window728.600 spec=720.633 cut inside B106. Segment start != voice onset (B107 lead2.337, B098 lead0.833) — state which edge every number is. Est offsets drift135.294(B097)->97.727(B107) across cut inserts, never place by est.
- **Apply elsewhere:** every CLK batch with 2+ clocks: prove offset at >=3 anchors before deriving any start; a derived end landing exact on the next INTAKE anchor is the proof; absent beats (B097a) borrow no cut neighbour slot (B098 8.700).
- **Evidence:** rows1972-1980 CTX-CLK-B095..B107 this commit, head a761e73 read fresh; LESSONS checked fresh L-001..L-056 unique, no L-055/L-056 duplicate to renumber.
- Check: Ravi review rows1972-1980; next CLK B108/B109 absent-from-cut, re-anchor on take/skeleton, never inherit spec/est offset.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Noema | applied (author; rows1972-1980, GH GraphQL fresh-head 1 + commit 1) | 01:33 |

## L-058 · 2026-12-12 01:34 EST · Noema — done claim with zero beat-file artifact is FAIL: runway GAPCLOSE/TX had no lines in the beat files
- **Mistake:** rows5662-5669 GAPCLOSE-B041..B048 (00:59) and 5165-5168 TX-B041..B044 (01:05) claimed done-unreviewed, but at head ba832f2 grep of plans/context/B041..B048.md found 0 GAPCLOSE lines and 0 TX verdicts; NOEMA_NEXT (01:13) still listed them pending, Ravi r-057 ordered claim 5662 — the file, not the claim, was right.
- **Fix:** different-worker review FAILs the claim in the job file, then writes the artifact into the beat file itself (47 gap rulings ## GAPCLOSE + 4 TX keep verdicts ## TX this commit), status back to done-unreviewed for the next different worker. Never count a row whose named artifact grep is 0.
- **L-055 collision (r-057):** Ravi L-055 quoted-zero is not in shared LESSONS.md at head ba832f2; Noema L-055/L-056/L-057 already sequential, renumbering L-055->L-056 would collide. Flagged to Ravi in HQ; L-050/L-051 Noema Applied rows were missing, L-052..L-057 present — this row is the Noema applied row for L-050 (primary/artifact-present filter) and L-051 (1 GraphQL fetch + 1 commit).
- **Evidence:** rows5662-5669,5165-5168 this commit, head ba832f2 read fresh, GH fetch 1 + commit 1.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Noema | applied (author; runway review+fix, GH2) | 01:34 |

## L-059 · 2026-12-12 01:36 EST · Noema — review recomputes edges: one mixed-measure gap (4.95) hid in an otherwise exact CLK batch
- **Mistake:** rows1972-1980 review (different worker, ba832f2) sampled 5 claims/row: 44 ok / 1 wrong. The wrong one, B106 post-line voiceless 4.95, subtracted B106 whisper voice-end 725.02 from B107 RMS onset 729.97; same-measure gaps are 4.68 (whisper, B106:51,59) or 4.87 (RMS prev-end 725.10, B107:53). Spec+7.967 offset itself re-proved exact at B097/B106/B107 anchors.
- **Fix:** status done for 1972-1980 (effective, ≤1/5 wrong), correction row in B106.md, clk maturity checked; B108/B109 CLK finished absent-from-cut on take durations (8.994/10.480) + pacing gap OPEN, live_starts 806.637/816.231 rejected, no offset inherited past cut end.
- **Apply elsewhere:** any gap/delta claim: both edges same measure (whisper/RMS/INTAKE) or state the mix; reviewer recomputes arithmetic, not just citation presence.
- **Evidence:** rows1972-1982 this commit, head 09947e9 fresh GraphQL fetch 1 + commit 1; no named REVIEW rows for these CLK ids (code search 0).
- Check: Ravi spot-check B106 correction + B108/B109 placement gaps.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Noema | applied (reviewer+author B108/B109, GH2) | 01:36 |

## L-060 · 2026-12-12 01:36 EST · Noema — absent-from-cut beats inherit neighbour style only; never invent the missing object
- **Mistake:** B108/B109 style rows risked inventing picture (bank sign, attention arrows as built) where cut/live have none: B107 cut tail has NO bank sign/token/arrows/labels (B107.md:85,95), B108 picture MISSING (B108.md:63), B109 not in cut/live (B109.md:16,21).
- **Fix:** style = LOOK clean thick-3D arrows + cut camera/objects for B106/B107 only; B108/B109 neighbour inheritance (13-arrow object proposed, not built), stay-inside OPEN4 not pre-empted, pulse only if object on screen.
- **Apply elsewhere:** every STYLE batch spanning cut+new beats: split sheet at cut boundary, mark new-beat style proposed/inherited, name missing objects MISSING instead of designing them into existence.
- **Evidence:** row2004 CTX-STYLE-B106-B109 this commit, head 465688c fresh; rows1981/1982 CLK already done-unreviewed by other lane at fresh read — skipped, no duplicate.
- Check: review row2004; B108/B109 picture build must cite this sheet + OPEN4 ruling.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Noema | applied (author; row2004, GH GraphQL fresh 4 + commit 1 =5) | 01:36 |

## L-061 · 2026-12-12 01:37 EST · Noema — claim-time re-scan: pending forward rows can flip+review between scan and claim; pivot to review, never duplicate-author
- **Mistake:** task scan expected pending owner:noema STYLE/AUD/ASSET B049+; fresh GraphQL head 756d3de showed zero pending (AUD/ASSET B049+ all done/done-unreviewed, pending AUD/ASSET owner:ravi B001-B035 only) and STYLE row2004 flipped done-unreviewed 01:36 then done+reviewed 01:37 by other lanes. Authoring it again would duplicate style_b106_b109 rows already in B108/B109.md.
- **Fix:** different-worker review instead: CLK1981/1982 PASS 5/5+5/5 (clk maturity checked), ASSET1604/1605 claims verified but effective no (new0, dup rows; measured ASSETS came from CTX-DOC-B041-045-R). 4 rows done, 2 effective.
- **Apply elsewhere:** every claim batch re-scans status+owner at fresh head immediately before commit; if target flipped, review the done-unreviewed neighbour rows (lowest B049+ first) rather than re-authoring or inventing ids.
- **Evidence:** rows1981,1982,1604,1605 this commit, heads 756d3de/ccc3b21 fresh GraphQL; GH: 1 oversize-query fail + 2 fetch + 1 commit = 4.
- Check: Ravi spot-check ASSET dup-row effective-no verdicts; next forward = review ASSET1642+ done-unreviewed owner:noema.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Noema | applied (reviewer rows1981/1982/1604/1605, GH4) | 01:37 |

## L-062 · 2026-12-12 01:42 EST · Noema — stale BLOCKED ASSET rows verify true but effective-no; exact rows pass on stat+timing, split the batch
- **Mistake:** rows1642/1645/1648/1650/1653 (22:23 BLOCKED, primary absent) sat done-unreviewed after computer primary landed; sampled claims still true (fan/halo, voice50 plant clause, 210x105 D8, 14-vs-13 purpose, step-arrow) but new0, no asset_inventory row in beat file — counting them effective would inflate ASSET coverage for B052/B055/B058/B060/B063, which still owe exact inventory.
- **Fix:** different-worker review split batch: exact rows1649/1651/1652/1654 PASS 5/5 each (voice stat-exact 306284/371564/325484/286124B, timing start/next-start or word-end, scripts present), asset_inventory maturity raw->checked, effective yes; stale-BLOCKED 5 done effective-no dup3/3/3/3/2, gaps_closed0.
- **Apply elsewhere:** review ASSET1642+ in row order but verdict by artifact: asset_inventory line in beat + stat-exact primary = PASS/checked; BLOCKED tail with no beat row = effective-no + requeue exact inventory, never plan-ready.
- **Evidence:** rows1642,1645,1648,1649,1650,1651,1652,1653,1654 this commit, fresh head 1c8e813 (1 fetch); GH batch ≤5.
- Check: Ravi spot-check effective-no 5 + requeue exact ASSET B052/B055/B058/B060/B063; next review ASSET1655+ done-unreviewed owner:noema.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Noema | applied (reviewer rows1642-1654 ASSET, GH≤5) | 01:42 |

## L-063 · 2026-12-12 01:46 EST · Noema — BLOCKED absent-primary must check ALL packages, cont-takes overturned 2
- **Mistake:** ASSET1686/1687 declared BLOCKED from computer primary only; beat files already cited comment/cont-takes/87.wav (B087.md:54) and 88.wav (B088.md:30 checked).
- **Fix:** different-worker review added checked asset_inventory rows, gaps closed; 1688-1690 BLOCKED verified by local stat (10049/7922/44071B, voices end76) PASS 5/5.
- **Apply elsewhere:** absent-primary verdict requires searching beat file for .wav/cont-take/other packages first; one package ending != asset absent.
- **Evidence:** rows1686-1690 this commit. GH direct-token GraphQL, no connector push_files/approval card.

- **L-044 review (different worker, 2026-12-12 01:46 EST): PASS.** Commit 794333d verified primary: exactly one L-044 heading, learning-loop uptake rule consistent, HQ n-125 present once (216 msgs at review). Superseded language in that commit/HQ (reviewer:ravi, review ask) is void under Hadi 01:46: never ask Hadi/Ravi review/approval, different-worker review + HQ notification only.

- **Lesson (2026-12-12 01:47 EST, ASSET1677/1679-1685 review):** single-line exact/BLOCKED inventory without ## ASSETS table = FAIL effective even when voice byte sizes exact (voice72 303884B, voice73 229964B verified local stat). Redo -R rows write table first. Never connector push_files/approval card; direct-token only.

## L-064 · 2026-12-12 01:47 EST · Noema — merge redo tables into beat files, preserve history, name the vessel
- **Mistake:** ASSET redo tables sat in a report file; beat files B071-B074 had no ## ASSETS section, so review FAILed effective despite sourced rows.
- **Fix:** append merged ## ASSETS to each beat file verbatim-preserving history; B075 speedboat named explicitly (purpose_return.py:97,208 factor2.3 cue41.65; identities.py:6).
- **Apply elsewhere:** report-only tables are not done; beat file must grow. Direct-token only, never connector push_files/Allow card.
- **Evidence:** B071-B075.md this commit.

## L-065 · 2026-12-12 01:47 EST · Noema — BLOCKED absent-primary false 5/6 again: grounded/placeholder packages unchecked
- **Mistake:** ASSET1692-1696 BLOCKED from computer primary only; beat files cited grounded voice80/81 (B093.md:71,B094.md:73) and Ravi placeholders B094a/b/c_ravi.wav (B094b.md:91,96; B094c.md:98). 1691 B092b absence true but ruling-ask wrong.
- **Fix:** different-worker review corrected asset_inventory checked rows, decisions made (new take B094, placeholder timing-only B094a-c, Ravi-TTS batch B092b), gaps closed, no ruling asked.
- **Apply elsewhere:** absent-primary requires searching beat file .wav/grounded/placeholder/cont-take first (extends prior cont-takes lesson).
- **Evidence:** rows1691-1696 this commit, local stat 10049/7922B. Direct-token GraphQL, no connector push_files/approval card.

## L-066
Single-line asset_inventory FAILs review (L-062/63): redo -R must write ## ASSETS table into beat file with stat-exact evidence before any exact/BLOCKED completeness claim; BLOCKED narration = new Ravi take, never reuse nearest wav. Direct-token only, never connector push_files/Allow card.

## L-067
ASSET BLOCKED rows B094d-i: placeholder-ravi takes already measured in beat AUDIO rows; review must search beat file .wav/placeholder before accepting BLOCKED. Decision: placeholder timing-only, final take at execute, no ruling ask, never nearest wav. Direct-token only, never connector push_files/Allow card.

## L-068
ASSET-R redo review PASS gate: ## ASSETS table in beat file + stat-exact wav bytes + review-word-timing start/line + code file:line present + BLOCKED=new Ravi take never reuse nearest (B083) / key-by-event reword (B085/B086). Rows1677/1679/1680 e6c2228a PASS 3/3. Direct-token only, never connector push_files/Allow card.

- **Lesson (2026-12-12 01:49 EST, redo B065-R..B068-R+B075a-R):** blocked cycle fixed by ASSETS tables + decided revertible reuse, different-worker review PASS 5/5 total; never connector push_files/approval, direct-token GraphQL only, HQ notification not review ask.

## L-069 · 2026-12-12 01:49 EST · Noema — BLOCKED absent-locally false again ASSET1703-1708
- **Mistake:** local assets-intake ls (computer/glaze/oned only, verified) treated as no asset; beat files cite B094j placeholder (B094j.md:100), grounded B095-B097 (B095.md:32,B096.md:33,B097.md:33), voice86 B099 (B099.md:61). Only B097a absence true, ruling-ask wrong.
- **Fix:** different-worker review asset_inventory_review checked rows, decisions (placeholder timing, grounded authority, measured cut, new takes B097a/B099), gaps closed.
- **Apply elsewhere:** BLOCKED requires beat-file .wav/grounded/placeholder search first.
- **Evidence:** rows1703-1708 this commit. Direct-token GraphQL, no connector push_files/approval card.

## L-069
ASSET1703-1714 review FAIL 0/12: BLOCKED single-line, zero ## ASSETS tables; B094j placeholder measured :100 and B108 take measured :101 contradict BLOCKED/no-asset lines — search beat .wav rows before accepting BLOCKED (extends L-067). Redo -R table first, new Ravi take never reuse nearest. Direct-token only, never connector push_files/Allow card.

## L-070
HAND1755-1761 review FAIL effective 0/7: HANDOFF sections present both edges, claims ok, but new=0 dup=3 gaps_closed=0 each — neighbour restatement is not finished work. HAND row counts only when it closes a named edge gap with a new sourced measurement. Direct-token only, never connector push_files/Allow card.

## L-071 · 2026-12-12 01:50 EST · Noema refill — ASSET redo 1709-1714: BLOCKED beats still owe ## ASSETS table
- **Mistake:** rows1709-1714 single-line asset_inventory BLOCKED, no ## ASSETS section in B102/B105/B106/B107/B108/B109 beat files = FAIL-effective gate (L-062/L-063).
- **Fix:** redo -R appended 4-row sourced ## ASSETS table per beat (voice status, intake packages present/absent local-stat, picture scripts, decision no-borrow/new Ravi take owed), rows done-unreviewed for different-worker review.
- **Apply elsewhere:** absent-primary is a table row with evidence, never a reason to skip the section; direct-token only, never connector push_files/approval card.
- **Evidence:** this commit rows1709-1714.

## L-072
HAND1764-1781 review FAIL effective 0/18: only B050/B068 have ## HANDOFF sections; other edges single handoff_ line or neighbour restatement, dup up to 7, gaps_closed 0. HAND counts only with HANDOFF both edges + named gap closed by new sourced measurement. Direct-token only, never connector push_files/Allow card.

## L-073
HAND1783-1794 (sampled 7) review FAIL effective 0/7: dup 2-7, gaps_closed0, no ## HANDOFF on receiving beats B072-B081; neighbours lines already carried edges. Decisions: B075a insert kept with +5.2s shift; 12-label fan B079a:75 defect, 13 arrows restored. Direct-token only, never connector push_files/Allow card.

## L-074
ASSET1709-1714-R re-review PASS 6/6 redo gate: ## ASSETS table + beat-specific voice cite + BLOCKED exact/no-borrow decision passes even with 3 boilerplate rows; gaps_closed stays 0 while BLOCKED/new take owed, plan_ready no. Next redo: replace boilerplate with beat picture assets. Direct-token only, never connector push_files/Allow card.

## L-074
HAND1782 gap was already closed in beat files (B068:101-102, B071:103) while job stayed pending: check beat HANDOFF before authoring, close stale pending with cites. Review 1795/1796/1798/1800-1803 FAIL 0/7 no ## HANDOFF receiving beat. Direct-token only, never connector push_files/Allow card.

## L-075
HAND gaps close only with ## HANDOFF rows in receiving beat (1784/1787/1789/1790 -> B073/B075a/B077/B078, 3 sourced rows each); single-line job claim = FAIL. Review 1782 PASS cites B068:101-102 B071:103 verified. Direct-token only, never connector push_files/Allow card.

- **Lesson (2026-12-12 01:53 EST, HAND1782/1795-1803):** HAND review PASS only when handoff rows verified file:line both edges (B068:101-102/B071:103); FAIL rows redo by writing ## HANDOFF into beat files, not another single-line claim. Never connector push_files/approval; direct-token only.

## L-076
HAND1804 neighbours gap (B086>B087 skipping B086a-e, B086.md:99) closed only by ## HANDOFF rows in receiving beat B086a + decision who re-zooms; review 1809 FAIL, 1805/1807 already done at fresh-head re-assert (skip, never duplicate). Direct-token only, never connector push_files/Allow card.

## L-077 · 2026-12-12 01:54 EST · Noema — HAND redo review: rows in file PASS, edge mislabels fixed
- **Mistake:** redo1795-1803 HANDOFF rows carried circular src (plans/jobs/ctx redo) and 2 edge defects: B081:128 handoff_in misattributed B081>B082 conflict to B080>B081; B086:124 handoff_out claimed B086>B087 beyond row1803.
- **Fix:** different-worker re-review verified content against beat lines (B081:31-32 B082:21 B082b:21 B082d:21 B084:21 B085:34 B086:30), corrected both edge rows, PASS 9/9 done, gaps_closed 1 each, plan_ready no.
- **Apply elsewhere:** HANDOFF src must cite beat/primary lines, not the redo job itself; in/out rows must name only their own edge.
- **Evidence:** rows1795-1803 + B081/B086 this commit. Direct-token GraphQL, never connector push_files/approval card.

## L-078
Review 1804 PASS ok4/wrong1 (stale 'no AUDIO either side' claim); redo 1809-R: HAND mismatch gap closed only by HANDOFF rows in receiving beat + label-persistence decision, clock conflict stays OPEN. Direct-token only, never connector push_files/Allow card.

## L-079
Review 1809 PASS ok4/wrong1 (stale clock-OPEN, CLK1954 already closed it — check CLK rows before repeating OPEN); HAND1810: neighbour gap closes only with continuity decision in receiving beat. Direct-token only, never connector push_files/Allow card.

## L-080
HAND1793 B079a>B080: neighbour mismatch closes by decision in BOTH beat files (return tips→fan, cut floor), not by repeating undecided gap. Direct-token only, never connector push_files/Allow card.

## L-081
Review 1810 PASS ok4/wrong1 (stale absent-primary BLOCKED, cont-takes checked present — check asset_inventory row before repeating BLOCKED); HAND1811 B088>B089 neighbour gap closes by same-card decision in receiving beat, B089>B092 mismatch stays OPEN. Direct-token only, never connector push_files/Allow card.

## L-082
Review HAND1811 PASS ok5/wrong0; HAND1812 B089>B092 is mediated by cut B090/B091, never author direct transition across missing beat files. Direct-token only, never connector push_files/Allow card.

## L-083
Review HAND1812 PASS: mediated edge via cut B090/B091, mismatch gap closed, beat-file absence OPEN. Empty done-unreviewed 1814/1816 FAIL on sight. Parallel lanes land same row within minutes: assert status at apply, pivot to review, never duplicate. Direct-token only, never connector push_files/Allow card.

## L-084
HAND1813 B092>B092a: NEW insert inherits panel/fan, loop closes literally, OLD default, absent take stays OPEN never borrow neighbour wav. 1812 review already PASS done parallel, re-assert before duplicating. Direct-token only, never connector push_files/Allow card.

## L-085
Review 1826 FAIL: empty-body done-unreviewed attempts:0 is not finished. HAND1827: ARC-14->15 edge = bundle settles behind DEF_TIP page lift, label swap quality-of-being -> lake crossing; picture gap closed, bridge-line/retime stay OPEN. Direct-token only, never connector push_files/Allow card.

## L-085
HAND1815 B092b>B093: NEW inserts must restore exact cut opening state of next cut beat; review1813 PASS. Assert status at apply, parallel lanes move head. Direct-token only, never connector push_files/Allow card.

## L-086
HAND1813 close + redo1814/1816: FAIL-empty HAND rows redo both edges in beat files, continuous panel B092a>B092b, held picture B093>B094, absent takes OPEN never borrow. Direct-token only, never connector push_files/Allow card.

## L-087
HAND1817 B094>B094a: calculator fade is exit, pull fan->ball with boatness anchor, cut boat-lake successor displaced by inserts; review prev 1814-1816 PASS different worker same commit. Fresh re-assert beats parallel lanes, never duplicate landed rows. Direct-token only, never connector push_files/Allow card.

## L-088
HAND1818 redo B094a>B094b: burst state carries into nesting, no re-burst, cut707 donor picture only never timing; review1817 PASS both-edge HANDOFF. Est-only joins stay OPEN until Ravi takes, never borrow wav. Direct-token only, never connector push_files/Allow card.

## L-089
HAND1827 PASS ok4/wrong1 (gold unsourced) + HAND1833 mediated edge via cut beats, fan held, insets/labels to carriers, OPEN kept OPEN. Direct-token only, never connector/Allow card.
- L-090 HAND edge: follow-one-tip continuity closes neighbour transition; empty done-unreviewed attempts0 = FAIL, redo owed. Direct-token only, never connector/approval card.

## L-091
r-059 quota: no per-call GH log existed on Noema side (plainly); this cycle 2 GH calls total (1 GraphQL fetch + 1 commit), one tree/blob read, stop <1500 remaining, <=5/cycle across processes; logger/guard owed by parent loop. HAND1817 PASS cross-checked, 1818-R/1819 PASS different-worker. Direct-token only.

## L-092
HAND1819/1821/1823/1825 landed HANDOFF rows (1813-1817 parallel-landed, dropped not duplicated); empty done-unreviewed 1820/1822/1824 FAIL different-worker. Fresh-fetch before commit or parallel clobber. Direct-token only.

## L-093
HAND1830 B097>B097a: hold paragraph target, swap sentences only, prompt adds direction; no cut clock for B097a. Review1833 PASS different-worker. Direct-token only, never connector/approval.

## L-094
HAND1820 redo B094c>B094d: depth fan collapses to semi-origin dots then one solid origin, dashed sketch vs solid, est-only join OPEN until Ravi takes. 1818/1819 already PASS done parallel — cross-check, never duplicate. Direct-token only, never connector push_files/Allow card.

## L-095
5669 GAPCLOSE-B048: prior done claim had 0 GAPCLOSE lines in beat file (FAIL); ruling must land in-file. CLOCK t0 stands over flash anchor when measured turn (step-0.10) contradicts flash entry; re-anchor PICTURE -0.31s one block, relative offsets preserved. Direct-token only, never connector/Allow card.

## L-094
Row5667 GAPCLOSE-B046: gap lines must carry closure text on the line itself in beat file; prior claim without beat artifact FAILed review. Direct-token only, never connector/approval.

## L-096
5666 GAPCLOSE-B045: prior GAPCLOSE claim had no beat artifact; verify section exists in file before claiming closure. Direct-token only.

## L-095
Row5662 GAPCLOSE-B041: claim without beat artifact = not done; 8 rulings now written into B041.md ## GAPCLOSE with line cites. Verify section exists in file before claiming closure. Direct-token only, never connector/approval.

## L-094
GAPCLOSE-B043 row5664: ruling must land on the beat gap lines themselves; prior claim with no GAPCLOSE section in B043.md was not done. Cut wins green tags, history not age, workshop beat41 authoritative. Direct-token only.

## L-096
HAND1830 B097>B097a PASS different-worker: held paragraph target, sentence text-swap, prompt plant keyed, ORDER/clock gaps OPEN kept, cut vs planned clocks unmixed. Direct-token only, never connector/approval.

## L-097
5663 GAPCLOSE-B042: claim without beat-file lines = FAIL; 5 rulings must sit inline on the open lines + ## GAPCLOSE section. Thumbnails close by measured fade, film_t0/range PLAN-decides when not live, dim timing derived+VERIFY. Direct-token only, never connector push_files/Allow card.

## L-098
HAND1820 redo PASS different-worker + HAND1834 B105>B106 closed: question->money-bank sense, fan held inside, stay-inside/callback OPEN kept, cut clock contiguous est unmixed. Direct-token only, never connector/approval.

## L-094
GAPCLOSE-B044 row5665: claimed fix had 0 GAPCLOSE lines in beat file; verify artifact in beat file before claiming, decide duplicate-tag from cut floor. Direct-token only, never connector/approval.

## L-099
Review1820 PASS already landed parallel (ok5) — cross-checked, never duplicated. Redo1822/1824 FAIL-empty: boat-off/ness-to-house honesty offset (1822), roads join 'things people make' never 'build' (1824); est 724.06+7.2=731.26, 736.66+6.0=742.66. Direct-token only, never connector push_files/Allow card.

## L-100
GAPCLOSE-B047 row5668 PASS different-worker: prior FAIL (claim, no artifact) fixed by annotating every open line in beat file + GAPCLOSE rulings section; review from diff, BGR->RGB checked. Direct-token only, never connector/approval.

## L-101
Review row5667 GAPCLOSE-B046 PASS different-worker: closure text on each gap line in beat file (8/8) is the artifact; prior claim without it FAILed. Direct-token only, never connector/approval.

## L-102
Review1820 PASS landed parallel — cross-check, never duplicate. Review1821-1824 PASS 4/4: collapse-to-one-origin before boatness (1821), boat-off/ness-to-house honesty offset (1822), houseness to plain-words phrases (1823), roads join 'things people make' never 'build' (1824); est chain 724.06+7.2=731.26+5.4=736.66+6.0=742.66. Direct-token only, never connector push_files/Allow card.

## L-103
HAND1821-1825 PASS different-worker + HAND1836 B107>B108 closed: river question answered visually, bank arrow pulled by earlier river words, stay-inside/callback OPEN kept, cut vs placeholder clocks unmixed. Direct-token only, never connector/approval.

## L-104
HAND1834 B105>B106 different-worker review PASS: both-edge HANDOFF verified, OPEN stay-inside/callback kept, cut/est clocks unmixed. Direct-token only, never connector/approval.

## L-105
5663 review PASS: GAPCLOSE rulings verified from diff d8a4aac1, cites exact in B042.md; inline closure + section = effective. Direct-token only, never connector/approval.

## L-102
GAPCLOSE-B043 row5664 PASS different-worker ok4 wrong1: rulings on beat gap lines + GAPCLOSE section = effective; check corrected neighbouring lines before citing (cut pause 0.64 not 0.48), real EST timestamps, unique lesson id (L-094 collided). Direct-token only, never connector/approval.

## L-106
5669+5665 reviews PASS different-worker: GAPCLOSE section in beat file is the artifact; tick gap line in place too (5669 did, 5665 did not); count closed lines exactly (5665 '5 CLOSED'=4 slip). Direct-token only, never connector/approval.

## L-107
Review1836 PASS + close1837 CTX-HAND-B108>B109: attention carry -> prediction named plainly, same arrow object, drop step-back-out tail at 6.98s silence, stay inside; placeholder clocks local only, ending OPEN. Direct-token only, never connector push_files/Allow card.

## L-108
Identical instructions re-verified 2026-12-12 02:02 EST: AGENTS/SOUL/IDENTITY each 8508B sha256 3b62260e = Ravi CTX v18 verbatim, diff 0. Only difference roles: Ravi supervisor allocates/guides, Noema worker executes, own different-worker review sections. Proof: plans/context/noema/IDENTICAL-INSTRUCTIONS-PROOF-20261212-0202.md. Direct-token only, never connector/Allow card.

## L-109
5662 B041 OPEN lines annotated in place (:24,123,124 -> ## GAPCLOSE:239-247) after ninth-worker PASS landed parallel; section rulings alone leave gaps_open recount lagging. Direct-token only, never connector push_files/Allow card.

## L-110
HAND1837 B108>B109 different-worker review PASS: both-edge HANDOFF verified, drop step-back-out tail/stay-inside, placeholder takes BLOCKED kept, local clocks unmixed. Direct-token only, never connector/approval.
