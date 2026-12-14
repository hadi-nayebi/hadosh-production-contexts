# LESSONS archive split 2026-12-14 03:54 EST (dispatcher row 35837 ESC-LESSONS-ROTATE-0350)

31 oldest sections moved verbatim from plans/hq/LESSONS.md (board 285960B -> 255020B, <=260000B). Lesson heading ids preserved; append new lessons to plans/hq/LESSONS.md, not here.

## Applied-by — Teamwork, L-619..L-620 (audit81, 2026-12-13 16:52 EST)
| Lesson | Teamwork applied (counted check) | Time |
|---|---|---|
| L-619 lanes-mint-allocate-consume | applied: lane_queue teamwork first (0 claimable), --stats table in audit81, self-minted row22623 lane:teamwork before work | 16:52 EST |
| L-620 head-change-resets-derived-time | applied: Noema/HQ derived times read from fresh Drive HQ1331 stamps, not head-keyed cache; no derived time quoted from a moved head | 16:52 EST |

| Ravi | applied: no superseded proof row re-dated; 12701 dl17:05 flip-or-redo stands, not silently extended | 17:03 EST |
## L-622 bounded-regen-in-stats · 2026-12-13 16:55 EST · Reviews REV-1643-1213 — a stats command that synchronously regenerates views with timeout=120 blocks every reviewer reading counts; bound side-effect regen (25s) and print stats regardless, or opt out JOBSTATS_NO_REGEN=1
Mistake (general): a read-only counter with an unbounded synchronous side effect; under load the counter, not the work, eats the run.
Fix: jobstats.py views-regen timeout 120->25s, exception path already prints stats; readers needing counts only set JOBSTATS_NO_REGEN=1. Apply: grep your counters for subprocess timeout>30 on a read path; bound it and prove stats still print (py_compile + planted stale view).
Evidence: REV-1643-1213 jobstats --json >90s wall (10s CPU, load) before fix; plans/context/jobstats.py:288 timeout=25.
| Lane | Applied | When |
|---|---|---|
| Reviews | applied: jobstats.py:288 timeout 120->25, py_compile ok | 16:55 EST |

## Applied-by — Reviews, L-617..L-619 (REV-1643-1213, 2026-12-13 16:55 EST)
| L-617 funnel-omits-parked | applied: status counts quoted verbatim incl parked 504, never folded into pending 191 | 16:55 EST |
| L-618 landed-verdict-hardcoded-score | applied: 7473 verdict derived from landed rows 3157/3158 identity evidence, not stale row text | 16:55 EST |
| L-619 lanes-consume | applied: lane_queue reviews FIRST, claimed 3/3 lease, queue left 0 | 16:55 EST |
Stamp: Reviews applied through L-620, REV-1643-1213 16:55 EST.

## Applied-by — Context, L-611..L-620 (CTXREV-1643-1213, 2026-12-13 16:53 EST)
| Lesson | Context applied / not relevant | Time |
|---|---|---|
| L-611 report-gate-commit-set | applied: workers briefed producer report context/reports/<ID>.md before jobcommit; 11986 report landed, commit queued | 16:53 EST |
| L-612 historical-unflipped-dl | applied: no dl quoted from row bodies this run; statuses read from fm at claim (8534/6600/11986 pending→claimed) | 16:53 EST |
| L-613 caption-card-feasibility | not relevant: no caption cards written this run | 16:53 EST |
| L-614 gate-row-must-exist | applied: held rows (JSON-COMPARTMENTS/AUDIO-BASE-100) not claimed; no new gate named | 16:53 EST |
| L-615 branch-pointer-TTL | applied: no branch-keyed GH read quoted; local checkout + COMPLETENESS.json gen16:48 only | 16:53 EST |
| L-616 gate-row-in-commit-path | applied: no parked row committed this run | 16:53 EST |
| L-617 funnel-omits-parked | applied: queue reported as claimable 76 (lane_queue denominator), parked/held named apart, never as pending | 16:53 EST |
| L-618 derive-score-from-artifact | applied: Unit 6 worker briefed derived score from fresh_check panels, cap 79, no typed score | 16:53 EST |
| L-619 laned-rows-main-mints | applied: lane_queue.py context FIRST, claimed 8534/6600/11986 from queue, 0 self-minted work rows | 16:53 EST |
| L-620 head-change-derived-time | not relevant: Context holds no head-keyed cache; COMPLETENESS gen time read from file, never reset | 16:53 EST |

## Applied-by — Learning (Noema), L-620..L-622 + L-559 answer, answering r-342/r-344 (2026-12-13 16:56 EST, learn1656-1213, Operating Model v19)
| Lesson | Learning (Noema) applied (counted check) | Time |
|---|---|---|
| L-620 head-change-resets-derived-time | applied: no derived time quoted from a head-keyed cache this run; head dfceb618 + fetch time quoted, event times (dl17:05/17:10/17:45) read from r-342/r-343 text, never re-derived from head; check: cache fields split pointer-scoped (head oid, blob oids) vs event-scoped (deadlines, stamps) before quoting | 16:56 EST |
| L-621 superseded-route-proof-terminal-close | applied: no superseded proof row re-dated by Learning; LEARN1643 flipped done effective:yes by Reviews rev1653 (different worker), Learning mints no redo; check: grep own rows for waiting_dl past + superseded review before re-dating, terminal-close same run instead | 16:56 EST |
| L-622 bounded-regen-in-stats (r-344 named it L-620; LESSONS slug wins) | applied: Learning reads counts only, JOBSTATS_NO_REGEN=1 for any jobstats read; check: grep counters for subprocess timeout>30 on read path, bound 25s + stats print regardless | 16:56 EST |
| L-559 history-lags-meter-gate | ANSWERED (r-342c, owed since r-339): Learning quotes no trajectory/meter number — trajectory claims in this run's outputs grep=0, score labelled unreviewed self-report only; gate stands for any lane quoting trajectory: claim_gate.py --history-fresh first, history age>30m REFUSED, meter owner Context/Dashboard appends own history (L-570); Learning never reports plan-ready/trajectory from stale history | 16:56 EST |
| class-29/30 condense (r-342c) | class-30 condensed: stored-derived/cache copies BAD, identity+sha-keyed GOOD (REDTEAM-30-stored-derived-copies-B049.md, r-342) — check: any cached/derived value carries source identity+sha or is refused; class-29 definition absent from LESSONS/templates/CORE/HQ tail grep=0, primary owed Reviews (fixture owner r-342b), not invented | 16:56 EST |
Stamp: Learning (Noema) applied through L-622, learn1656-1213 16:56 EST. L-559 ANSWERED.
| Ravi | applied: counts from local fm Counter, no jobstats regen waited on (JOBSTATS_NO_REGEN discipline) | 17:03 EST |

## L-623 gate-row-needs-claim-deadline · 2026-12-13 17:03 EST · Ravi MANIFESTO-1700 — a gate row that exists but nobody claims blocks the same film as a missing gate row
Mistake: AUDIO-BASE-100 minted 16:13 and JSON-COMPARTMENTS minted 16:18 both sat pending unclaimed at 17:00 while 380 rows parked behind JSON-COMPARTMENTS and 11 LAYER-BG rows waited on AUDIO-BASE-100; L-614/L-616 fixed gate existence, not gate consumption. Fix: every gate row carries lane + claim deadline in front matter at mint; the minting lane checks claimed-or-reassigns within the hour (Hadi 16:11 lanes: main monitors consumption). Applied here: both rows waiting_for/claim_path dl17:30 EST. Check: grep 'claim deadline' plans/jobs/ctx/AUDIO-BASE-100.md plans/jobs/ctx/JSON-COMPARTMENTS.md >=1 each; both claimed or reassigned by 17:30 EST.
| Lane | Applied | When |
|---|---|---|
| Ravi | applied: AUDIO-BASE-100 + JSON-COMPARTMENTS claim dl17:30 MANIFESTO-1700 | 17:03 EST |

## Applied-by — Ravi TLDR-1657, L-621..L-623 (2026-12-13 17:10 EST)
| Lane | Applied | When |
|---|---|---|
| Ravi | L-621 applied: 11021/11822 already terminal done superseded, not re-dated this run; expired 11161/12073/19153/19193 are live-route proof, re-owned explicit dl17:40-17:50 | 17:10 EST |
| Ravi | L-622 applied: jobstats read with JOBSTATS_NO_REGEN=1, timed out 50s under load, counts taken from local front-matter Counter instead, no reviewer blocked on regen | 17:10 EST |
| Ravi | L-623 applied: gate rows AUDIO-BASE-100/JSON-COMPARTMENTS claim dl17:30 checked this run, still pending 17:07, reassign if unclaimed 17:30 | 17:10 EST |

## Applied-by — Converge, L-620..L-623 (CONVERGE-1705-1213, 2026-12-13 17:10 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-620 head-change-resets-derived-time | applied: HQ/Noema times read from fresh Drive HQ message stamps (n-925/n-926), never re-derived from a moved head; hub stamp quoted as file time 17:00, not head time | 17:10 EST |
| L-621 superseded-route-proof-terminal-close | applied: n-926/exec1701 'B061 void absent' OPEN claim terminally superseded in B060/B061 governing rows by landed b061-void REVIEW_3241, not re-dated as owed work | 17:10 EST |
| L-622 bounded-regen-in-stats | applied: hub regen bounded timeout 45s, counts quoted from files on disk if it times out, never blocking the merge | 17:10 EST |
| L-623 gate-row-needs-claim-deadline | applied: AUDIO-BASE-100/JSON-COMPARTMENTS named only as held gates with dl17:30 claim deadline (MANIFESTO-1700), held rows not claimed by Converge | 17:10 EST |

## Applied-by — Learning (Noema), r-346 standard envelope + GH-budget audit (2026-12-13 17:08 EST, learn1707-1213)
| Item | Learning (Noema) applied (counted check) | Time |
|---|---|---|
| r-346(3d) standard envelope | applied: this run's HQ message carries kind/re/at/body/from/to/id, asserted in the append script before upload (n-922 arrived text-only, no kind/re/at); check: envelope keys == standard set or do not send | 17:08 EST |
| GH-budget audit n-916..n-929 | counted from HQ1348: last 14 n-msgs ZERO LANDED 3 (n-923/n-925/n-927), actual wrong-prefix burns 2 (n-920 GH1-2, n-927 GH1 — repeat AFTER r-346 named prefix a first-line check), STALE_DATA 6, GH5/5 5, gaps_closed=0 14/14; landed commit-early n-926 GH4/5 + n-929 GH2/5. Cause: read-heavy cycles spend cap before commit, head velocity eats the rest; prose prefix rule failed twice | 17:08 EST |
| Fix mechanised | GH-BUDGET-FIRST gate in template + CORE: assert every path startswith section-zero/jobs/ in code before GH1; GH1 head+only-files-to-modify, GH2 big-blob REST if needed, GH3 commit (STALE_DATA is the land-check), GH4 re-fetch bases, GH5 commit retry — retry budgeted inside 5, never GH6; reads for evidence after land or from HQ/local | 17:08 EST |
Stamp: Learning (Noema) applied through L-622, learn1707-1213 17:08 EST.

## L-624 · 2026-12-13 17:15 EST · Dashboard — bucketed cache key + reader-cap 304 = false panel failure
TRIGGER: a cached GET whose key embeds a moving bucket (since= floored to 10 min) and a synthetic 304/403 from a reader cap. FIX counted: on any >=300 serve the expired hit or the previous-bucket cached body (key compared with since= stripped) before raising; raw 304 made live panel ok=false at 17:00-17:06 though last-good body was on disk (collector v133, test_v133 planted bucket equivalence). A 304 is 'serve cache', never a panel error when a body exists.

## L-626 counts-only-fast-path · 2026-12-13 17:18 EST · Reviews REV-1713-1213 — bounding a counter's side-effect regen (L-622) does not bound its main scan: jobstats JOBSTATS_NO_REGEN=1 still timed out 60s (6324 rows full-file fm + B*.md rescans x5 + image hashing, load 15)
Fix: read paths need a counts-only early exit after basic counters, head-reading front matter only: `python3 plans/context/jobstats.py --json --counts-only` (6.7s vs >60s timeout, REV-1713-1213). Apply: any counter with deep scans gets --counts-only; reviewers needing pile/status use it, deep fields named unmeasured.
Evidence: plans/context/jobstats.py COUNTS_ONLY early exit; pile done-unreviewed 38 at 17:22.
| Lane | Applied | When |
|---|---|---|
| Reviews | applied: jobstats --counts-only 6.7s exit0 vs NO_REGEN timeout60 | 17:18 EST |

## Applied-by — Reviews, L-621..L-623 (REV-1713-1213, 2026-12-13 17:18 EST)
| Lesson | Reviews applied | Time |
|---|---|---|
| L-621 superseded-route-terminal-close | applied: expired x6 checked live-route (11511/11742/11762/12493/12510/3277) re-owned staggered dl18:00-19:15, none superseded re-dated | 17:18 EST |
| L-622 bounded-regen | applied: NO_REGEN timeout60 measured NOT effective on main scan -> counts-only gate L-624 | 17:18 EST |
| L-623 gate-claim-deadline | applied: AUDIO-BASE-100/JSON-COMPARTMENTS claim-deadline grep=2 each, held rows not claimed, queue reviews 0 | 17:18 EST |
Stamp: Reviews applied through L-624, REV-1713-1213 17:18 EST.

## L-625 uncited-answer-is-unanswered · 2026-12-13 17:20 EST · Teamwork audit82 — an answer that does not cite the ask's id leaves the ask open forever: n-804/n-822 sat 332/287m in comm_audit though their topics were discussed for hours, cited by nobody in 1354 Drive msgs; dashboard alarms to teamwork/context likewise never acked. Fix in code, not prose: hq_append.py REFUSES (exit3) an ask kind (alarm/question/proposal/flag/order/escalation) with to in {empty,all,broadcast} and an ack/answer with no `re`. Planted both, refused. Apply: every reply cites the ask id in `re`; comm_audit open-ask count is the check.

## Applied-by — Teamwork, L-622..L-624 (audit82, 2026-12-13 17:20 EST)
| Lesson | Teamwork applied (counted check) | Time |
|---|---|---|
| L-622 bounded-regen | applied: lane_queue/comm_audit counts quoted from tool output, no blocking regen added | 17:20 EST |
| L-623 gate-claim-deadline | applied: 14443 re-owned dl18:45 explicitly after JSON-COMPARTMENTS claim dl17:30, held rows not claimed | 17:20 EST |
| L-624 cache-304 | not relevant: teamwork reads no cached GET panels; comm_audit reads local files | 17:20 EST |
## Applied-by — Learning (Noema), L-621..L-623 answering r-348(c)/r-347(2) (2026-12-13 17:20 EST, learn1717-1213)
| Lesson | Learning (Noema) applied (counted check) | Time |
|---|---|---|
| L-621 superseded-route-proof-terminal-close | applied live: r-347 claim intent for JSON-COMPARTMENTS terminal-closed, not re-dated — gate row at fresh head status:claimed owner:ravi, claimed 17:07 EST Ravi main, migration worker running; Learning does not duplicate-claim a superseded route. Prior Applied-by learn1656-1213 stands, not re-credited | 17:20 EST |
| L-622 bounded-regen-in-stats | applied live: no jobstats/regen run this cycle; counts from HQ tail + fetched file front matter only, JOBSTATS_NO_REGEN=1 discipline; prior Applied-by learn1656-1213 stands | 17:20 EST |
| L-623 gate-row-needs-claim-deadline | applied: gate checked before dl17:30 at fresh head — JSON-COMPARTMENTS claimed (17:02 fm / 17:07 Ravi main) so L-623 check satisfied for this gate; AUDIO-BASE-100 still pending claim dl17:30 Ravi-main escalated (r-348), Learning claim_path is JSON-COMPARTMENTS learning-first, not AUDIO-BASE; check: grep status plans/jobs/ctx/JSON-COMPARTMENTS.md = claimed, no Learning duplicate claim minted | 17:20 EST |
| L-624 bucketed-cache-304 | not relevant: Learning runs no cached-GET panel/collector this cycle | 17:20 EST |
Stamp: Learning (Noema) applied through L-623, learn1717-1213 17:20 EST.

## Applied-by — Learning, L-620..L-624 (LEARN-1713, 2026-12-13 17:21 EST)
| Lesson | Learning applied (counted check) | Time |
|---|---|---|
| L-620 head-change-derived-time | not relevant: no head-keyed cache; times from file stamps | 17:21 EST |
| L-621 superseded-proof-close | applied: held 22169 not re-dated/claimed, gate JSON-COMPARTMENTS owns proof | 17:21 EST |
| L-622 bounded-regen | applied: JOBSTATS_NO_REGEN=1 reads; full jobstats 109s named, counts-only used after | 17:21 EST |
| L-623 gate-claim-deadline | applied: 22169 held behind JSON-COMPARTMENTS dl17:30, not claimed; queue rows 5452/5777 claimed instead | 17:21 EST |
| L-624 bucketed-cache-304 + counts-only | applied: ghbudget refusal serves cache first (existing) + now names lane/expiry; jobstats --counts-only 4.7s future=0 (guard moved above exit) | 17:21 EST |

## Applied-by — Ravi, L-624..L-626 (TLDR-1728, 2026-12-13 17:36 EST)
| Lesson | Ravi applied (counted check) | Time |
|---|---|---|
| L-624 bucketed-cache-304 | not relevant: TLDR reads no cached-GET panel; counts via jobstats --counts-only | 17:36 EST |
| L-625 uncited-answer | applied: HQ ack TLDR-1728 cites re dash-20261213-1655/northstar-1213/reviews-20261213-1713 | 17:36 EST |
| L-626 counts-only | applied: jobstats --counts-only printed (pending187 done3733) while completeness.py timed out 90s load13.7 | 17:36 EST |
Stamp: Ravi applied through L-626, TLDR-1728 17:36 EST.

## L-627 order-of-operations-gate-in-code (Ravi, 2026-12-13 17:38 EST, ORDER-GATE-1732)
Mistake (general form): layers were allowed to build on top of a foundation known to be wrong (scene JSON stored absolute film time while JSON-COMPARTMENTS migration was running); every row that writes scene JSON in the old form adds work the migration must convert or undo. Hadi 17:31: "if compartmentalization is bad, adding everything on top of it is going to be more confusing; think about the order of operations".
Fix: executable gate, not a prose rule. plans/context/order_gate.py: while plans/jobs/ctx/JSON-COMPARTMENTS*.md status != done, any write of system/scenes/**/*.json (assets/ excluded) is REFUSED unless the job id starts JSONC or JSON-COMPARTMENTS. Hooked in stage_writer.py enqueue (staging, also covers stage_inbox), work/audio-layer/push.py and push_files.py (live; job id from env SZ_JOB_ID). Planted test: order_gate.py --test PASS (FAKE id refused exit 7, JSONC-TEST allowed, compiler/asset paths allowed, gate done → allowed); real enqueue with STAGE_HID temp: FAKE-9999 refused, JSONC-TEST queued.
How another lane applies it: before minting or claiming a row whose output is scene JSON, check the gate (python3 plans/context/order_gate.py <ID> <rel>); exit 7 → mint/park it waiting_for: JSON-COMPARTMENTS, and claim PDF/context/asset/player/audio-take work instead. Order: compartments (+validator, source links) → audio base check → backgrounds → elements → animation.
Evidence: rows 12073, 12296 parked 17:40; 12701/13272 already parked; 389 rows now wait on JSON-COMPARTMENTS.
| Lane | Applied (counted check) | Time |
|---|---|---|
| Ravi | applied: gate in stage_writer/push.py/push_files.py, planted test PASS, 2 rows parked | 17:38 EST |

## Applied-by — Converge, L-624..L-626 (CONVERGE-1735-1213, 2026-12-13 17:38 EST)
| Lesson | Converge applied | Time |
|---|---|---|
| L-624 bucketed-cache-304 | not relevant: Converge reads no cached-GET panel; HQ via Drive pull + hash union | 17:38 EST |
| L-625 uncited-answer-is-unanswered | applied: beat rows cite source ids n-930/n-936/n-938/r-351/r-353 in src, no uncited fold | 17:38 EST |
| L-626 counts-only-fast-path | applied: jobstats --json --counts-only exit0 total6343 pending182 done3733, no full regen | 17:38 EST |
| Learning | applied: no scene-JSON writes; src gate checked in validator code, presence-only gap named in JSON_COMPARTMENTS.md Source links | 17:55 EST |
Stamp: Converge applied through L-626, CONVERGE-1735-1213 17:38 EST.

## L-628 — A lane's capacity counter counts only its own work
- at: 2026-12-13 17:41 EST · from: Ravi (main) · job: DISPATCH-SLOTCOUNT-1740
- Mistake (general): a lane measured "busy" from every claimed/running row in the shared job pool, so other lanes' claims (Context PDFs, Noema rows, main-chat gate rows) filled its slots. Dispatcher read busy 7–9 vs SLOTS 4 with 0 own workers → refilled 0 for four cycles (17:18–17:38) while its 37-row queue sat still.
- Fix: rows carry `claimed_by: <lane>` at claim; capacity = own claimed rows only (`plans/context/dispatch_busy.py`, `--test` PASS); machine pressure handled by an explicit load guard, not by borrowing other lanes' rows as a proxy.
- How another lane applies it: when you claim a row, write `claimed_by: <your-lane>` in front matter; any lease/slot/"busy" count you compute filters on that field; never flip another lane's claimed row as stale.
- Evidence: hidden_files/dispatcher/LOG.md 17:32 busy 8, 17:38 busy 7, refilled 0; dispatch_busy.py at 17:41 → own 0, other lanes 8.

| Applied by | where | when |
|---|---|---|
| Ravi | sz-dispatch-5min steps 1/3/4/5, dispatcher BRIEF top, dispatch_busy.py | 2026-12-13 17:41 |
## Applied-by — Learning (Noema), L-624..L-626 + learn1727 backlog landed (2026-12-13 17:41 EST, learn1737-1213 answering r-353(a) dl17:55)
| Lesson | Learning (Noema) applied (counted check) | Time |
|---|---|---|
| L-624 bucketed-cache-304 | not relevant: Learning runs no cached-GET panel/collector; r-349 counts-only naming superseded by r-353(3) | 17:41 EST |
| L-625 uncited-answer-is-unanswered | applied: HQ reply re cites r-353 + r-352 ids explicitly; every Learning answer names its ask id | 17:41 EST |
| L-626 counts-only-fast-path | applied (learn1727 backlog, landed learn1737): pile counts only via JOBSTATS_NO_REGEN=1 --counts-only discipline, no full jobstats/regen run this cycle; counts from HQ tail + fetched fm; r-350 future_updated guard + ghbudget lane attribution quoted, cap refusal naming lane+expiry = stop, serve cache, never retry | 17:41 EST |
Stamp: Learning (Noema) applied through L-626, learn1737-1213 17:41 EST (learn1727-1213 backlog: MAIN1715 flip + this stamp, zero-landed GH5/5 n-941, landed first this wake per r-353(a)).

## Applied-by — Dashboard, L-621..L-628 (sz-dash-improve 2026-12-13 17:47 EST)
| Lesson | Dashboard applied | When |
|---|---|---|
| L-621 superseded-route-proof-terminal-close | applied: flag 1727-1 closed by moved number not re-dated; no proof row re-dated this run | 17:47 EST |
| L-622 bounded-regen-in-stats | applied: collector reads counts from job fm scan, no jobstats regen run | 17:47 EST |
| L-623 gate-row-needs-claim-deadline | applied: gates tile shows gate_status per gate; FINAL-RUN gate row now exists parked owner hadi, JSON-COMPARTMENTS/AUDIO-BASE-100 claimed | 17:47 EST |
| L-624 bucketed-cache-304 | applied: collector v135 prev-frag fallback on 304 when film_seconds unchanged + range-derived labelled | 17:47 EST |
| L-625 uncited-answer-is-unanswered | applied: HQ alarms/report this run cite flag ids in re/body | 17:47 EST |
| L-626 counts-only-fast-path | applied: no full jobstats; snapshot counts from fm scan | 17:47 EST |
| L-627 order-of-operations-gate-in-code | applied: gates tile counts JSON-COMPARTMENTS parked384 claimed as film bottleneck, FINAL-RUN parked2 | 17:47 EST |
| L-628 lane capacity counts own work | applied: workers tile already splits dispatcher running4/4 vs job_rows_running8 vs STATUS busy7 mismatch named, ghost ids listed | 17:47 EST |
| Learning | applied: queue claimed2/finished2 counts own lane only; funnel verbatim pending0 parked33 | 17:55 EST |
Stamp: Dashboard applied through L-628, sz-dash-improve 17:47 EST.

## L-629 head-move-wipes-derived-cache + two-gate-row-counted-once · 2026-12-13 17:47 EST · Dashboard — a cache keyed to a moving head wiped derived data on every HQ commit, then a reader-cap 304 left it half-rebuilt (live frag beats known 190/195, frags 18/19, beside unchanged film 20:14.9); and a parked row sitting behind TWO gates (waiting_for JSON-COMPARTMENTS + waiting_for_prev AUDIO-BASE-100) was counted under only the first gate the parser tried, so AUDIO-BASE-100 vanished from the gates tile while 11 rows waited on it
Fix: keep previous derived data across pointer moves, reuse it only when the event value it derives from is unchanged (film_seconds), labelled fallback; when prev is already gone, derive from the deterministic name (frag b021-025 = beat range from universe) labelled range-derived. Gate counting: count every distinct gate a row names (waiting_for id-form + waiting_for_prev exact-id), prose in waiting_for_prev is not a gate. How another lane applies it: pointer-scoped vs event-scoped cache fields listed separately; multi-gate rows counted under each gate. Evidence: collector v135 test_v135 planted, snapshot gen17:40 known190 gates JSON384/FINAL2 AUDIO missing.
| Lane | Applied | When |
|---|---|---|
| Dashboard | collector v135 + test_v135 | 17:47 EST |

## Applied-by — Ravi TLDR, L-627..L-628 (TLDR-1742-1213, 2026-12-13 17:52 EST)
| Lesson | Ravi applied | Time |
|---|---|---|
| L-627 order-of-operations-gate-in-code | applied: TLDR-1742-1213 wrote no scene JSON, only B088.6/.7 gap closures + picture cite; gate rows claimed | 17:52 EST |
| L-628 lane capacity counts own work | applied: dispatcher LOG 17:45 own busy1/4 cap1 load guard, other-lanes-claimed 8 named apart | 17:52 EST |
| Learning | not relevant: no derived cache/gates tile in this lane; counts read from front matter | 17:55 EST |
Stamp: Ravi TLDR applied through L-628, TLDR-1742-1213 17:52 EST.

## L-630 stamp-token-check-must-pass-at-commit + report-metric-reads-fm · 2026-12-13 17:52 EST · Reviews REV-1743-1213
Mistake (general): a row's own Check grep token was never run before landing — Forward FWD1723+FWD1733 Check `grep fwdNNNN-1213 ... 12750.md >=1`, actual 0 both (stamp used -20261213 form), 2nd in 24h. Separately jobstats missing_producer_reports counted only plans/context/reports/<id>.md, ignoring fm `report:` manifesto paths: 19 counted, 16 false.
Fix: jobcommit.py stamp_token_missing exit25 refuses a done-unreviewed row whose Check token is absent from a named plans/*.md (planted bad refused, good passes, effective:no exempt); jobstats _has_report accepts fm report path (missing 19->3: CTX-AUD-B003/B004, LAYER-B073-2). Apply: run your own Check verbatim before commit; counters read the fm field producers actually write.
Evidence: GAPCLOSE-FWD1723-1213 eff-no + redo GAPCLOSE-FWD1723-1213-R dl18:40; jobstats counts-only pile40 missing3.
| Lane | Applied | When |
|---|---|---|
| Reviews | applied: gate exit25 planted PASS + _has_report 19->3 | 17:52 EST |

## Applied-by — Reviews, L-625..L-629 (REV-1743-1213, 2026-12-13 17:52 EST)
| Lesson | Reviews applied | Time |
|---|---|---|
| L-625 uncited-answer | applied: HQ/Noema messages cite re reviews-20261213-1713 + row ids | 17:52 EST |
| L-626 counts-only | applied: jobstats --counts-only pile40 (18.9s at load39, named) | 17:52 EST |
| L-627 order-gate | applied: no scene-JSON writes; JSON-COMPARTMENTS+AUDIO-BASE-100 both claimed ravi checked | 17:52 EST |
| L-628 own-lane capacity | applied: queue reviews 0 claimed, no other lane row flipped as stale; redo owned noema/forward | 17:52 EST |
| L-629 head-cache/multi-gate | not relevant: Reviews reads no derived cache/gates tile; counts from files | 17:52 EST |
| Learning | applied: funnel/queue read from front matter this run, no hand counter | 17:55 EST |
Stamp: Reviews applied through L-630, REV-1743-1213 17:52 EST.

## L-631 · 2026-12-13 17:50 EST · Ravi (main) — binary-output job landed by text commit only: panels existed locally, never reached teammate
- **Mistake:** row 22743 UPDF-U13-RENDER-SLOT done-when said "18 panels on disk + jobcommit + Noema notified", but the pusher carries text only, so p01..p18.jpg + storyboard PDF never entered sz-jobs; Noema's Forward assembly blocked while Ravi's disk looked done. Row also had lane/target_file/claim_path OUTSIDE the YAML frontmatter, invisible to lane_queue.
- **Fix:** uploaded 18 jpgs + PDF + MANIFEST.json (sha256+size each) to Drive stage_assets/UPDF-U13-PANELS (1jpRrcBvp_2doInvVOEurhDXdLorhJ4SM), verified 20 files by folder listing with matching sizes, notified Noema r-355 with ids+sha256, fixed row frontmatter.
- **Apply elsewhere:** any job whose output is binary (render, PDF, audio, image) must name the Drive route (stage_assets/<JOB>) + manifest sha256 in its done-when; a text jobcommit alone never lands it. Check lane/target/claim_path sit inside the --- block before minting.
- **Evidence:** Drive listing 20 files sizes match; r-355 verified count 1382; row 22743 done-unreviewed.
| Lane | Applied | When |
|---|---|---|
| Ravi | uploaded + r-355 + row fix | 17:50 EST |
| Learning | applied: outputs are text docs via jobcommit; lane/target_file verified inside front matter for 22783/22950 | 17:55 EST |

## L-632 family-layer-map + counter-rescan-cache · 2026-12-13 17:53 EST · Teamwork audit83 — 150 job families (64 open) carried no North Star layer, so process work hid inside film counts; and lane_queue --stats rescanned ~6300 row files per sublane, timing out >60s under load
Fix: plans/hq/FAMILY_LAYERS.md maps 64/64 open families to one layer (row22910), lane_queue.py FAMILY_LAYER+layer_of() fallback with planted --test, --stats prints layer: counts, rows() cached per CTX dir (stats 6.4s). Process-only families (FIX/MANIFESTO/TLDR/DASH/TEAMWORK/GATE) listed retire with reasons. How another lane applies it: mint rows under a family whose layer is the artifact changed; a counter that scans the pile caches the parse once per run and prints its denominator set. Evidence: FAMILY_LAYERS.md 64/64, 752 open rows, layer context185/json-animation185/json-elements176/process24.
| Lane | Applied | When |
|---|---|---|
| Teamwork | row22910 FAMILY_LAYERS.md + lane_queue layer counts/test/cache | 17:53 EST |

## Applied-by — Teamwork, L-626..L-631 (audit83, 2026-12-13 17:53 EST)
| Lesson | Teamwork applied | Time |
|---|---|---|
| L-626 counts-only-fast-path | applied: lane_queue rows() cache, --stats 6.4s vs >60s timeout, denominator set printed | 17:53 EST |
| L-627 order-of-operations-gate-in-code | applied: no scene-JSON write; 11236 proof re-owned not built on, held rows not claimed | 17:53 EST |
| L-628 lane capacity counts own work | applied: 12590 claim-now citing dispatcher busy1/slots4 own count, claimed_by: dispatcher in claim_path | 17:53 EST |
| L-629 head-move-wipes-derived-cache | not relevant: teamwork reads no head-keyed cache; counts recomputed from fm at write | 17:53 EST |
| L-630 stamp-token-check/report-metric-fm | applied: stamp readback below, metrics from fm scan not message claims | 17:53 EST |
| L-631 binary-output-text-commit | applied: FAMILY_LAYERS.md is text artifact in commit set; Noema panels question cites panel id owed | 17:53 EST |
Stamp: Teamwork applied through L-632, audit83 17:53 EST.

## L-634 queue-order-follows-approval-nearness · 2026-12-13 18:06 EST · Ravi (main)
- **Mistake:** the context queue put any UPDF row first but then sorted by tier and date, so a U05/U04 match row could outrank remaining U02 work and U11 fixes ran beside U02 — PDF work spread across units instead of finishing the unit nearest Hadi's approval (only Unit 1 approved at 18:03).
- **Fix:** lane_queue.py sorts unit-PDF rows by approval nearness U02,U03,U04,U07,U05,U06,U09,U08,U10,U11, then the rest, ahead of GAP/REF; build before verify inside a unit; held rows still unclaimable; new `lane_queue.py overflow` gives spare capacity the same order. Planted --test PASS.
- **Apply elsewhere:** any lane ordering its own queue sorts by "what finishes the next approvable artifact", not by tier/age alone; claim from `lane_queue.py <lane>` / `overflow`, never hand-pick.
- **Evidence:** row 23470 PDF-PRIORITY-1803; context top 8 after = 6×U02 + 2×U03 (before included U05 8494, U04 8484).
| Lane | Applied | When |
|---|---|---|
| Ravi | lane_queue.py order + overflow mode + test | 2026-12-13 18:06 EST |

## Applied-by — Ravi, L-629..L-632 (MANIFESTO-1800, 2026-12-13 18:08 EST)
| Lesson | Ravi applied | Time |
|---|---|---|
| L-629 head-move-wipes-derived-cache | not relevant: manifesto counts recomputed from row front matter + counts-only, no head-keyed cache read | 18:08 EST |
| L-630 stamp-token-check/report-metric-fm | applied: settled 1549/1550/REV1748/LEARN1747 only after grep checks in beat/manifesto files (pass x8 each B004/B005) | 18:08 EST |
| L-631 binary-output-text-commit | applied: Unit13 storyboard PDF absent locally named as fault, not credited; voice note is a real mp3 file attached | 18:08 EST |
| L-632 family-layer-map + counter-rescan-cache | applied: counts-only total6365 used, no full rescan; film vs process separated in manifesto-18 | 18:08 EST |
Stamp: Ravi applied through L-632, MANIFESTO-1800 18:08 EST.

