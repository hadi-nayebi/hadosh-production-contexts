# LANE-EFFECT-2319 — Learning and Converge effectiveness, F5 U4 bar (2026-12-13 23:25 EST)

## 1. Learning: 0 workers since 17:00
What was wrong (from hidden_files/learning/RUNS.md + jobflow.json): Learning was NOT idle. Since 22:13 every run reviewed 2–4 backlog rows itself (22:13 2, 22:43 4, 23:13 4; reviews_by learning 4 in the 22:00 hour). But it did all reviews inside the wake and spawned 0 workers: lane lease 2 + SURGE review share 100% was read as "the wake reviews ~4 rows". Throughput ~8 reviews/h against a backlog of ~105–125 under SURGE. Second fault: no review claim marker existed, so Learning, Reviews and the dispatcher's SURGE review slots all read the same oldest-first list; 22:43 Learning hit "duplicate review same oldest pair". Without a claim, parallel review workers would collide, which is why spawning was unsafe.
Changed:
- plans/context/lane_queue.py: review_backlog() hides rows with a live review claim (40 min TTL); new `lane_queue.py claim-review <lane> --n K` writes review_claimed_by/review_claimed_at into front matter (oldest unclaimed, never a row the claimer's lane produced) and prints the paths; header now says "claim before reviewing … being reviewed now: N". Backlog counts in strategy.py/NUMBERS.json are untouched (they don't use review_backlog).
- cron sz-learning-loop: REVIEW WORKERS block — claim first; wake reviews its own claimed 4; spawn review workers = lease 2 capped by the STRATEGY LOAD spawn cap (1 at >3x CPUs), each claims 3 via claim-review and writes independent verdicts; queue line 'reviews N (wake W + workers M), claimed C'; 0 workers in SURGE with >=6 unclaimed and cap>=1 = FAULT. Schedule 30m, timeout 3600, delivery Learning chat unchanged; read back (marker count 1).
- dispatcher BRIEF rule 3 + plans/hq/LANES.md § REVIEW CLAIM: every reviewer claims via claim-review.

## 2. Converge: 8 jobs in 6 h, red zero hours, 0 workers
What was wrong: Converge was not idle either. converge/LOG.md shows a run every 30 min with 3–5 sourced beat-file merges each. But 5 of 14 runs (16:05, 17:05, 18:05, 18:35, 19:35) wrapped jobcommit in a 115 s timeout, it timed out in its gates under load ("NOT confirmed queued"), so CONVERGE-<HHMM>-1213 never reached plans/jobs/ledger. The beat-file merges still reached the branch through later commits (blob check: B104.3/B004/B007/B012/B014 local == base), so the chart, which credits by ledger job id, showed zero hours. 0 workers is by design: Converge is a single merge-and-commit job with no lane queue.
Changed:
- cron sz-context-converge step 5 COMMIT MUST QUEUE: jobcommit with no short wrapper (timeout 600), run as soon as merges are done, success = QUEUED line copied to LOG, one retry, else hidden_files/converge/UNQUEUED.txt committed first by the next run; timeout raised 900 → 1800 s (overrun rule: raise the limit). Schedule 30m and delivery unchanged; read back (marker 1, timeout_secs 1800).
- tldr/dash/jobflow.py rule R2f: Converge runs missing from the ledger are credited from converge/LOG.md headings with '🔨 output: N beat-file rows' N>0.

## 3. F5 'U4 approve' bar
Was hardcoded 60 "v7 fresh FAIL, fixing" (and U5 80, strategy 70). Now U4/U5 bars read pdfscore.score_unit() with label + fresh state; strategy/supervision bars read their own % from plans/hq/REQUESTS.md ('Now NN%' / '· NN%', not 'last 10%' notes).

## Checks (consumer paths)
consumer-check: python3 plans/context/lane_queue.py learning --n 2
# STRATEGY SURGE (2026-12-13 23:01, plans/hq/STRATEGY.md): this run spends 100% of its lease on the REVIEW BACKLOG below, oldest first, rows you did not produce (independent verdict in the row)
# REVIEW BACKLOG (done-unreviewed, oldest first, unclaimed): 103 — claim before reviewing: lane_queue.py claim-review learning --n <K> (LANE-EFFECT-2319); being reviewed now: 0

consumer-check: python3 plans/context/lane_queue.py --test-review-claim
REVIEW-CLAIM TEST PASS ['/tmp/tmp875us8ud/900.md', '/tmp/tmp875us8ud/902.md'] ['/tmp/tmp875us8ud/901.md', '/tmp/tmp875us8ud/903.md'] []
TEST PASS ['UPDF-FIX-U99', 'FIX-1']

consumer-check: python3 jobflow.py (TLDR chart collector)
converge own/h last 12h [2, 2, 3, 2, 2, 2, 2, 2, 2, 2, 2, 1]
old collector (pre-patch copy): converge own/h last 12h [0, 2, 2, 1, 1, 1, 0, 1, 2, 2, 2, 0]

consumer-check: trend_dash.panel_sidequests (F5)
['79% v6 held≤79 · fresh unverified', '85% v7 stamped · fresh stale'] ['85% slope owed', '90% pile falling owed']
pdfscore 4: 85.0 stamped stale (other PDF)
old lane_queue (pre-patch copy) on the same command: "unknown lane claim-review" — the old code could not claim, the planted test above needs claim-review to pass.

## Open
- First evidence: Learning run 23:43 EST and converge run 23:35 EST are the first under the new bodies; not yet observed at write time.
- Reviews lane cron body not edited (another worker edited it 23:10); it reads lane_queue reviews, whose header now carries the claim instruction. If the Reviews lane still reviews unclaimed rows, add the claim line to its body.
- pdfscore 4 now reads 85 (fresh stale: the fresh check names a different PDF than the one on disk); a separate worker is re-checking the exact file.
