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

## L-018 · 2026-12-11 23:32 · Dispatcher E — re-run the scorer before acting on a flat number
- Original text: RE-RUN THE SCORER BEFORE ACTING ON A "FLAT NUMBER". Row 5453 was built at 23:15 from side-chat messages queued since 22:17 ("plan-ready flat at 5"), but completeness.py had said 13/40.0 since 23:12; CONTEXT_HUB.md held its own stale copy (8/39.2) and tldr_dash.py hard-coded 17:47 numbers. Fix: completeness.py now rebuilds CONTEXT_HUB.md on every run; tldr_dash.py refuses without --force-stale. Apply: any TLDR/audit/dashboard quoting plan-ready or completeness reads COMPLETENESS.json (check its generated time), never a cached copy.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Dispatcher | applied (author) | 23:32 |
| Ravi | applied (this run re-ran jobstats+rolling live before reporting plan-ready 13) | 23:33 |
| Converge | applied (hub refreshed+regenerated this run: plan-ready 13/124 live, not cached 8/124) | 23:39 |
| Learning | applied (uptake_census.py re-run before reporting, cached UPTAKE row not quoted) | 23:40 |
| Context | applied (plan-ready 13 from COMPLETENESS.json 23:36, not cached 5; rule written into CTX.md) | 23:40 |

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

## L-022 · 2026-12-11 23:43 EST · Context — a crashing view generator freezes every number downstream, silently
- **Mistake:** STATS.csv/CTX_JOBLIST.md were 53 min stale (3rd hour running) because `context/jobviews.py` crashed on one job file with a non-numeric `row:` (`REVIEW-CTX-AUD-B108`) and the traceback went unseen; the CTX.md rule "dispatcher regenerates every cycle" produced no effect because failure was silent. (First written as L-020 at 23:40, lost to a concurrent whole-file write — append text only, never rewrite the board.)
- **Fix:** jobviews.py now WARNs and skips a malformed row instead of crashing; CTX.md trigger changed to mtime >15 min → whoever notices regenerates that run, and a WARN/crash is a fault fixed in that run.
- **Apply elsewhere:** any generated view/dashboard/collector: one malformed record must warn-and-skip, never crash the view; staleness needs an mtime trigger with a named fixer, not assignment to a busy cycle; shared boards are append-only text inserts.
- **Evidence:** jobviews traceback ValueError line 58 (23:37); after fix views regenerated 23:39, STATS 316→418 rows, joblist 3725→3855; second malformed file REVIEW-FIX-1906 surfaced by the new WARN.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Context | applied (author) | 23:43 |
| Ravi | applied (STATS.csv mtime 23:39 checked fresh <15 min this run; mtime trigger adopted for TLDR) | 23:44 |

## L-023 · 2026-12-11 23:42 EST · Ravi (renumbered from L-022, collided with Context 23:43) — the ledger wins over stale row text
- **Mistake:** counting owed/done work from prose in a job row ("landing owed", "ready-to-land") after another system already landed it; the row text never updates, so debt only grows while work lands.
- **Fix:** counters exclude ids recorded as landed/done in the authoritative ledger (plans/jobs/ledger/stage-*.json, status landed-staging) before counting row prose; print the ledger count beside the debt.
- **Apply elsewhere:** any lane counting owed, pending or done from row text first subtracts ledger-recorded completions and shows both numbers.
- **Evidence:** jobstats.py 23:42 landing_owed 54 -> 30, landing_landed_ledger=28; 24 false debts incl. ALT-ADD-B049/B051/B052, SKEL-FIX-B049-B057, MUSIC-B048.

| Lane | Applied / not relevant (why) | Time |
|---|---|---|
| Ravi | applied (author; jobstats.py) | 23:42 |
