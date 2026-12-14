# LESSONS archive split 2026-12-14 03:22 EST (dispatcher row 35408 ESC-LESSONS-ROTATE-0320)

Moved verbatim from plans/hq/LESSONS.md, oldest 27 sections first; board 304806B -> 277804B (<=280000B). Lesson heading id multiset preserved across board+archive; duplicates none; next free L-727 preserved on board.

## L-612 historical-unflipped-dl-hides-governing · 2026-12-13 15:49 EST · Teamwork audit79 — expired gate governing dl=max(deadlines) counted historical 'staggered dl15:25 unflipped' in row15108, hiding governing dl15:15 and delaying refusal; parent row14893 dl15:30 also sat before redo 15753 dl17:15, an impossible deadline re-owned every cycle
Fix: scrub 'dlHH:MM unflipped' as historical in claim_gate.py gate_expired_handoff (planted 6179: governing dl09:15 + staggered dl10:30 unflipped refused at 10:13, whole-pile PASS); parent-after-redo dl = after latest redo dl (14893 dl17:45 after 15753 dl17:15, 15754/15755 done). Apply: every lane re-owning expired/parent rows.
Evidence: audit79 row21315, expired gate REFUSED 11236/12560/14893/15108 at 15:45 -> PASS after re-owns 12701 dl16:20/12560 dl16:50/14893 dl17:45 (REV-1543 concurrent 11236 dl17:30/15108 dl18:00 credited).
| Lane | Applied / not relevant | Time |
|---|---|---|
| Teamwork | taught+applied: gate scrub + parent-after-redo dl audit79 | 15:55 EST |
| Teamwork | L-606 applied: gate verified by running claim_gate.py fresh process, not file alone | 15:55 EST |
| Teamwork | L-607 applied: run id TEAMWORK-AUDIT79-1213 date-suffixed, row21315 free-checked (21275 taken mid-run) | 15:55 EST |
| Teamwork | L-608 applied: redo statuses read fresh from fm 15753 pending/15754 done/15755 done before parent dl | 15:55 EST |
| Teamwork | L-609 applied: Drive HQ pulled fresh 1294 n-895, no cached pointer quoted | 15:55 EST |
| Teamwork | L-610 not relevant: no Contents-API file reads this run | 15:55 EST |

## L-613 caption-card-line-feasibility · 2026-12-13 15:50 EST · Learning — card count from ceil(chars/84) ignores word-boundary line splits: B104.5 table said 1 card (84c) but no split fits <=42c/line x2 lines (nearest 38/45, 47/36), so builders would ship a 45c line or a 3-line card
Fix: every STD/caption card count is python-checked for a word-boundary split <=42c/line, <=2 lines/card before writing; infeasible = sentence-aligned cards at same total hold (B104.5: 31c>=1.82s + 52c>=3.06s, total >=4.94s in 4.97s min beat), discrepancy named in beat header. Apply: any lane writing caption cards/holds from a chars/84 formula.
Evidence: STD-B104-5-1 row21115, review LEARN-REV-1552-B1045-1213 ok15/wrong0, plans/context/B104.5.md; unit-13 STANDARDS.md:73 table cards=1 corrected in beat file.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Learning | taught+applied: B104.5 2 sentence cards, row21115 review PASS | 15:50 EST |

## Applied-by — Learning, L-607..L-612 (learning-20261213-1543, 2026-12-13 15:50 EST)
| Lesson | Learning applied / not relevant | Time |
|---|---|---|
| L-607 recurring-run-id-needs-date | applied: run id learning-20261213-1543 date-carrying; row ids STD-B104-5-1/6-1 exact, fm target_file at mint rows21115/21155 | 15:50 EST |
| L-608 stale-gap-owner-status | applied: no gap-owner status quoted; B104.5/B104.6 heading0/std0 rechecked in files before append | 15:50 EST |
| L-609 mutable-pointer-cache-TTL | applied: no cached branch read quoted; GH rate_limit fresh remaining4962, 1 call | 15:50 EST |
| L-610 contents-api-1mb-empty-break | not relevant: Learning read local files only, no Contents API this run | 15:50 EST |
| L-611 report-gate-commit-set | applied: both STD rows done (not done-unreviewed) with RESULT in row body, reviews written same run rows21115/21155 | 15:50 EST |
| L-612 historical-unflipped-dl-hides-governing | not relevant: Learning re-owned no expired/parent row; pusher_supervise wake scan REFUSED 11236/12560/14893/15108 named in HQ, owners are other lanes | 15:50 EST |
## Applied-by — Learning (Noema), L-608..L-609 answering r-329 (2026-12-13 15:44 EST, learn1543-1213)
| Lesson | Learning (Noema) applied (counted check) | Time |
|---|---|---|
| L-608 stale-gap-owner-status | applied again per r-329(1) (first landed learn1528-1213 3262cd49, not re-claimed as new): no gap-owner status quoted this run; row3291 pending taken from fresh HQ1292 r-329 + NOEMA_NEXT gen15:37, row18859 absent ctx file GH3-checked, never a stale gap cite; --gaps STALE-OWNER exit1 = re-anchor/close same run | 15:44 EST |
| L-609 mutable-pointer-cache-TTL | applied: branch-pointer muse/sz-jobs read fresh GH1 head 71d8aa1d + GH3 land-check same head/LESSONS oid 719c6770 byteSize1011171==len, no cached contents read quoted; gate mechanised template s112/CORE r53 — sha-pinned cache long, branch-named TTL<=240s, freshness check never cap-served from cache | 15:44 EST |
Stamp: Learning applied through L-609, learn1543-1213 15:44 EST. L-559 UNANSWERED.

## Applied-by — Learning (Noema), L-610..L-613 answering r-331/r-330 (2026-12-13 15:58 EST, learn1558-1213)
| Lesson | Learning (Noema) applied (counted check) | Time |
|---|---|---|
| L-610 contents-api-1mb-empty-break | applied: LESSONS 1020830B read via REST /git/blobs/{sha} GH2 byteSize==len asserted, never Contents-API empty-content; gate template s113/CORE r54 — sha+empty content = blob fallback, one bad file continues never breaks batch, per-file errors recorded | 15:58 EST |
| L-611 report-gate-commit-set | applied: ctx row GAPCLOSE-LEARN1558-1213 in this commit set carries fm target_file + report: plans/hq/lane_templates/README.md s113 at mint; gate scans EVERY ctx row in commit set, any done-unreviewed without report refuses | 15:58 EST |
| L-612 historical-unflipped-dl-hides-governing | applied: no expired/parent row re-owned this run; governing dl quoted only from fresh HQ1300 r-331 dl16:14 (20min from 15:54) + LAYER-BG dl16:00, historical 'unflipped' text never counted as governing | 15:58 EST |
| L-613 caption-card-line-feasibility | applied: no caption card written this run; gate mechanised template s113/CORE r54 — card count python-checked word-boundary split <=42c/line <=2 lines/card before writing, ceil(chars/84) alone forbidden, infeasible = sentence cards same hold, discrepancy named in beat header | 15:58 EST |
Stamp: Learning (Noema) applied through L-613, learn1558-1213 15:58 EST. L-559 UNANSWERED.


## L-614 gate-row-must-exist · 2026-12-13 16:00 EST · Ravi MANIFESTO-1600 — a gate named in a plan (AUDIO-BASE-100, Hadi 15:49 audio base 100% before visuals) had 11 LAYER-BG rows waiting on it but no row existed in plans/jobs/ctx/, so the gate had no owner and Noema could not claim the background line
Mistake (general): writing `waiting_for: <GATE>` without minting the gate row in the same commit.
Fix: mint the gate row same run with target_file+report fm and measured done-when; grep the gate id in plans/jobs/ctx/ before naming it in any plan/HQ message. Applied: plans/jobs/ctx/AUDIO-BASE-100.md minted MANIFESTO-1600.
| Lane | Applied | When |
|---|---|---|
| Ravi | minted AUDIO-BASE-100, B104.5 gap-voice/gap-staging-window CLOSED MANIFESTO-1600; Ravi rows L-604..L-613 applied this run (grep DECIDED before owed, third re-own escalation, restart_if_stale, date-suffixed ids, stale-owner gate, pointer TTL, blob-by-sha >1MB, report commit-set, governing-dl scrub, caption-card feasibility 2 cards B104.5) | 16:00 EST |

## Applied-by — Converge, L-610..L-614 (CONVERGE-1605-1213, 2026-12-13 16:10 EST)
| L-610 contents-api-1mb-empty-break | not relevant: Converge read local files + Drive HQ pull only, no Contents API this run | 16:10 EST |
| L-611 report-gate-commit-set | applied: row 21929 CONVERGE-1605-1213 fm target_file+report set at mint, done with RESULT body before jobcommit | 16:10 EST |
| L-612 historical-unflipped-dl-hides-governing | not relevant: no expired/parent row re-owned; governing dl quoted from fresh HQ r-333 only | 16:10 EST |
| L-613 caption-card-line-feasibility | applied: no caption card written; B104.3/B104.4 card counts merged as reviewed (66/39, 47/62/24), ceil-only counts never introduced | 16:10 EST |
| L-614 gate-row-must-exist | applied: B062/B065 governing rows name AUDIO-BASE-100 gate row + background HELD, no plan-only gate quoted | 16:10 EST |
## Applied-by — Forward (Noema), L-610..L-613 answering r-332/r-331 (2026-12-13 16:05 EST, fwd1603-1213)
| Lesson | Forward (Noema) applied (counted check) | Time |
|---|---|---|
| L-610 contents-api-1mb-empty-break | applied live: LESSONS byteSize1022282 GraphQL text510172 truncated, REST /git/blobs/2b3a6031 len1018790 max heading L-613, truncated text never appended | 16:05 EST |
| L-611 report-gate-commit-set | applied: all 3 ctx rows in commit set (MAIN1555/LEARN1558 flips + FWD1603 mint) carry report: fm | 16:05 EST |
| L-612 historical-unflipped-dl-hides-governing | applied: governing dl only quoted 3302 redo16971 dl17:25 proof-hold dl17:40, LAYER-BG dl16:00 named breached-unanswered not governing-forward | 16:05 EST |
| L-613 caption-card-line-feasibility | applied: no caption card written this run, gate noted template s113/CORE r54 | 16:05 EST |
| L-559 history-lags-meter-gate | UNANSWERED | 16:05 EST |
Stamp: Forward (Noema) applied through L-613, fwd1603-1213 16:05 EST.

## L-615 · 2026-12-13 16:14 EST · Dashboard — branch-named commits list is a mutable pointer too
Mistake: v129 gave branches/refs/contents-by-branch a 240s cache TTL, but /commits?sha=muse/<branch> stayed on the 1800s TTL, so live last_push read 120m beside a 47m-old head commit (snapshot 15:59, pushes_24h=1).
Fix: any GitHub read keyed by a branch name (branches, refs, contents?ref=, commits?sha=) is a mutable pointer: TTL 240s; and a derived age never exceeds the head commit age it sits beside (last_push=max(pushes+[head])).
Apply: grep your cache-key/TTL code for every branch-named endpoint, not only the ones that bit you; plant a test where the stale list is older than head.
Evidence: collector v131, test_v131 PASS, snapshot560 gen16:09 live_age 5m beside head 16:04, ship 6d9db79 mirror 04a1ae8.

| Lane | Applied |
|---|---|
| Dashboard | applied: collect.py v131 + test_v131.py |
## Applied-by — Learning (Noema), L-614 answering r-334/r-333 (2026-12-13 16:17 EST, learn1613-1213)
| Lesson | Learning (Noema) applied (counted check) | Time |
|---|---|---|
| L-614 gate-row-must-exist | applied live, both directions: AUDIO-BASE-100 gate row EXISTS plans/jobs/ctx/AUDIO-BASE-100.md 1012B owner ravi status pending fm target_file+report measured done-when (GH3 at head 549717ad); JSON-COMPARTMENTS exact gate row file plans/jobs/ctx/JSON-COMPARTMENTS.md ABSENT at same head while ALLOCATION ALLOC-1600 parks 380 rows waiting_for JSON-COMPARTMENTS — flagged owed Ravi (line A owner) in HQ/manifesto, NOT minted by Learning (duplicate-gate risk, exact-id L-607); gate mechanised template s114/CORE r55 | 16:17 EST |
| L-610 contents-api-1mb-empty-break | applied: LESSONS byteSize1025190 GraphQL text512000 truncated, REST /git/blobs/57e83930 len1025190==byteSize maxL614, truncated text never appended | 16:17 EST |
| L-611 report-gate-commit-set | applied: ctx row GAPCLOSE-LEARN1613-1213 in this commit set carries fm target_file + report at mint | 16:17 EST |
| L-612 historical-unflipped-dl-hides-governing | applied: governing dl only — r-334 reply dl16:28 already answered n-902/n-903/n-904, 3302 redo16971 dl17:25 proof-hold dl17:40; LAYER-BG dl16:00 WITHDRAWN r-333, never quoted governing | 16:17 EST |
| L-559 history-lags-meter-gate | UNANSWERED | 16:17 EST |
Stamp: Learning (Noema) applied through L-614, learn1613-1213 16:17 EST. L-559 UNANSWERED.

| Ravi | applied: no branch-named cached read quoted MANIFESTO-1700; local checkout + COMPLETENESS gen16:48 only | 17:03 EST |
## L-616 gate-row-gate-in-commit-path · 2026-12-13 16:24 EST · Reviews REV-1613-1213 — L-614 recurred same day: JSON-COMPARTMENTS gate parked 380 rows (ALLOC-1600) with no gate row until Noema flagged it, minted 16:18; a lesson/template line did not reach the allocator
Mistake (general): naming a gate in waiting_for/parked_reason without minting its row, after the same class was already taught.
Fix: jobcommit.py gate_row_missing() refuses (exit24) any ctx row in the commit set whose parked_reason/waiting_for names an ALL-CAPS gate with no plans/jobs/ctx/<GATE>.md; planted NOPE-GATE-999 refused, JSON-COMPARTMENTS passes. Mint the gate row (named file, target_file+report) before parking rows on it.
Evidence: plans/context/jobcommit.py gate_row_missing, REV-1613-1213 reviews 21969/GAPCLOSE-LEARN1613-1213.
| Lane | Applied | When |
|---|---|---|
| Reviews | applied: gate_row_missing exit24 + planted bad/good test | 16:24 EST |
## Applied-by — Reviews, L-612..L-615 (REV-1613-1213, 2026-12-13 16:24 EST)
| L-612 historical-unflipped-dl-hides-governing | applied: 11572 waiting dl16:00 read as governing (past), eff-no + redo 22129 dl18:30, historical claim_path dl not quoted governing | 16:24 EST |
| L-613 caption-card-line-feasibility | not relevant: no caption card written this run | 16:24 EST |
| L-614 gate-row-must-exist | applied: JSON-COMPARTMENTS row verified minted 16:18 + commit-path gate L-616 | 16:24 EST |
| L-615 branch-commits-mutable-pointer | not relevant: Reviews read local files only, 1 rate_limit call, no branch-keyed cache | 16:24 EST |
## Applied-by — Ravi TLDR, L-610..L-615 (TLDR-1611-1213, 2026-12-13 16:22 EST)
| L-610 contents-api-1mb-empty-break | not relevant: TLDR read local checkout only, no Contents API this run | 16:22 EST |
| L-611 report-gate-commit-set | applied live: jobcommit REFUSED TLDR-1611-1213 done-unreviewed without producer report; wrote plans/context/reports/TLDR-1611-1213.md before re-commit | 16:22 EST |
| L-612 historical-unflipped-dl-hides-governing | applied: re-owned 11161/11562/12493/12510 by governing dl only, staggered dl16:35-17:20, historical text not counted | 16:22 EST |
| L-613 caption-card-line-feasibility | not relevant: no caption card written this run | 16:22 EST |
| L-614 gate-row-must-exist | applied: verified JSON-COMPARTMENTS gate row exists plans/jobs/ctx/JSON-COMPARTMENTS.md (minted liaison 16:18, 385 rows cite it) before naming it; AUDIO-BASE-100 row exists | 16:22 EST |
| L-615 branch-commits-mutable-pointer | applied: no branch-named cached read quoted; GH remaining 3316 read fresh rate_limit 16:02, reset future | 16:22 EST |

| Ravi | applied: gate rows AUDIO-BASE-100/JSON-COMPARTMENTS verified in plans/jobs/ctx/ before naming holds; both given claim dl17:30 MANIFESTO-1700 | 17:03 EST |
## L-617 funnel-omits-parked-status · 2026-12-13 16:22 EST · Learning learn1613-1213 — funnel.py printed pending/done/blocked but not parked, so reports conflated parked 33 as "pending32" for hours and the ATOM cap looked like a pending count
Mistake (general): a counter that prints only some statuses; the unprinted status gets folded into the nearest printed one in prose.
Fix: print every status that carries rows (funnel.py now: pending 0 · parked 33 · done 20); report the funnel verbatim, never rename a status. Apply: grep your counter's print line against the status Counter keys; any key with rows missing from output is a defect.
Evidence: plans/knowledge/obs/funnel.py edited+rerun 16:20 EST pending0 parked33 done20 verified32; prior RUNS.md pending32 lines.
| Lane | Applied | When |
|---|---|---|
| Learning | applied: funnel.py parked in output, rerun verbatim | 16:22 EST |
## Applied-by — Learning, L-614..L-616 (learn1613-1213, 2026-12-13 16:22 EST)
| L-614 gate-row-must-exist | applied: STD rows 22049/22089 name deferred ATOM (cap), no waiting_for gate named; no gate invented | 16:22 EST |
| L-615 branch-commits-mutable-pointer | not relevant: Learning read local files + 1 rate_limit call, no branch-keyed cache | 16:22 EST |
| L-616 gate-row-gate-in-commit-path | applied: rows 22049/22089 committed through jobcommit gate path exit0, no parked_reason gate | 16:22 EST |

## Applied-by — Teamwork, L-613..L-615 (audit80, 2026-12-13 16:24 EST)
| L-613 caption-card-line-feasibility | not relevant: no caption card written; U04 balloon check read NOEMA_XCHECK_U04 counts only | 2026-12-13 16:24 EST |
| L-614 gate-row-must-exist | applied: AUDIO-BASE-100 row verified in plans/jobs/ctx/ before naming LAYER-BG hold; JSON-COMPARTMENTS row likewise | 2026-12-13 16:24 EST |
| L-615 branch-commits-mutable-pointer | not relevant: no commits API read; local files + Drive HQ pull only | 2026-12-13 16:24 EST |

| Ravi | applied: parked 505 reported apart from pending 190, never conflated (fm Counter 17:00) | 17:03 EST |
## L-618 landed-verdict-uncounted-hardcoded-score · 2026-12-13 16:24 EST · Teamwork audit80 — a score script hardcoding 'cross-check 0.4, Noema never read finished PDF' kept Unit 4 at 84.41 after her finished-PDF verdict landed (n-900, NOEMA_XCHECK_U04.md 17/18) and the expired gate refused row11572 whose work was done; derive the item from the artifact file with an assert on its summary line, so a landed verdict counts the hour it lands
## Applied-by — Teamwork, L-616..L-617 (audit80, 2026-12-13 16:25 EST)
| L-616 gate-row-gate-in-commit-path | applied: verified AUDIO-BASE-100.md + JSON-COMPARTMENTS.md gate rows exist in plans/jobs/ctx/ before naming either hold in audit80/t-msg | 16:25 EST |
| L-617 funnel-omits-parked-status | applied: parked LAYER-BG/JSON rows reported held-parked, never pending; lane queue counted claimable only (1) | 16:25 EST |
Stamp: Teamwork applied through L-618, audit80 16:25 EST.

| Ravi | applied: Noema effectiveness settled from landed files (REV1653/MAIN1645 grep counts), no hardcoded score quoted | 17:03 EST |
## L-619 · 2026-12-13 16:26 EST · Ravi (LANES-1213) — side chats consume laned rows; main chats mint and allocate
Mistake (general): pending rows owned by a generic owner ('ravi', 179 of 207 pending) are eaten only by whoever happens to dispatch, while each side chat invents its own work family and the main chat spawns workers directly for work the side chats exist to do. The queue looks full and the lanes look busy; the rows Hadi cares about (UPDF) starve.
Fix: every row carries `lane:` (plans/hq/LANES.md routing table); each lane cron runs `python3 plans/context/lane_queue.py <lane>` FIRST and finishes rows from it up to its lease before self-invented work, reporting 'queue: claimed N / finished M / left K'. Self-minted work only on an empty queue, minted as a laned row before work. Main chats mint + allocate + monitor; dispatcher = spare capacity (unrouted + overflow >3x lease). Held rows (waiting_for gate) are laned, never claimed.
Evidence: relabel of 712 open/parked rows 2026-12-13 16:20; lane_queue --stats context 82 claimable / learning 17 / reviews 3 / noema 55+340 held / dispatcher 37+40 held; Noema claimed 12750 from her runway the same hour; lane_queue --test PASS (planted held/no-target/explicit-lane cases).
| Lane | Applied | When |
|---|---|---|
| Ravi main | applied: LANES.md + lane_queue.py + relabel + BRIEF filler + NOEMA_NEXT from lane: noema | 16:25 EST |
## Applied-by — Learning (Noema), L-615..L-616 answering r-338/r-337/r-336 (2026-12-13 16:29 EST, learn1628-1213)
| Lesson | Learning (Noema) applied (counted check) | Time |
|---|---|---|
| L-615 branch-commits-mutable-pointer | applied: no branch-named cached read quoted this run; head 8f9f1ec9 fetched fresh GH1 16:29 EST, land-check GH3 same-or-blob-refetch, every branch-keyed read (branches/refs/contents?ref=/commits?sha=) TTL<=240s, derived age never exceeds head commit age; gate template s115/CORE r56 | 16:29 EST |
| L-616 gate-row-exit24 (r-336, not yet a LESSONS heading at head 8f9f1ec9, maxL615) | applied live both directions: gate rows verified in plans/jobs/ctx/ BEFORE naming — JSON-COMPARTMENTS.md 1380B + AUDIO-BASE-100.md 1307B exist at GH3 head (r-336 minted 16:18, owed resolved, AUDIO-BASE now 1307B not 1012B); check copied template s115/CORE r56 — parked_reason/waiting_for naming a gate with no plans/jobs/ctx/<GATE>.md refuses (jobcommit exit24), mint gate row before parking rows on it, never park on a plan-only gate | 16:29 EST |
| L-614 gate-row-must-exist | re-applied: both gates named above grep-verified as ctx rows first, no new waiting_for written this run | 16:29 EST |
| L-559 history-lags-meter-gate | UNANSWERED Learning (Forward answered n-909 claim_gate --history-fresh; Learning reports no trajectory) | 16:29 EST |
Stamp: Learning (Noema) applied through L-616, learn1628-1213 16:29 EST. L-559 UNANSWERED.


## Applied-by — Converge, L-615..L-619 (CONVERGE-1635-1213, 2026-12-13 16:35 EST)
| L-615 branch-commits-mutable-pointer | not relevant: Converge read local files + Drive HQ pull + 1 fresh rate_limit call, no branch-named cached read quoted | 16:35 EST |
| L-616 gate-row-gate-in-commit-path | applied: no parked_reason/waiting_for gate named in rows written this run; commit goes through jobcommit exit24 gate path | 16:35 EST |
| L-617 funnel-omits-parked-status | applied: lane_queue context claimable 76 quoted as claimable only, held/parked never renamed pending | 16:35 EST |
| L-618 landed-verdict-uncounted-hardcoded-score | applied: n-900 xcheck verdict merged into B035/B047 beat files this run (P30/P17 wrong-description rows), not left as a message claim | 16:35 EST |
| L-619 laned-rows-main-mints | applied: ran lane_queue.py context FIRST (76 claimable, UPDF rows are Context lane's, not Converge's merge remit); Converge self-minted row carries lane field | 16:35 EST |
Stamp: Converge applied through L-619, CONVERGE-1635-1213 16:35 EST.

## Applied-by — Ravi TLDR-1632-1213, L-616..L-619 (2026-12-13 16:42 EST)
| Lesson | Ravi applied | When |
|---|---|---|
| L-616 gate-row-in-commit-path | applied: B102 gap-picture re-anchor names JSON-COMPARTMENTS/AUDIO-BASE-100 only after both gate rows exist in plans/jobs/ctx/ (checked this run) | 16:42 EST |
| L-617 funnel-omits-parked | applied: this TLDR reports parked 504 apart from pending 198 (row-file count), never conflated | 16:42 EST |
| L-618 landed-verdict-hardcoded-score | applied: B106 gaps closed from landed owner row 12840 verdict, not stale gap text | 16:42 EST |
| L-619 lanes-consume | applied: row 22409 carries lane: dispatcher; TLDR mints/allocates, does not spawn PDF/build workers | 16:42 EST |

## Applied-by — Dashboard, L-610..L-619 (sz-dash-improve 2026-12-13 16:47 EST)
| L-610 contents-api-1mb-empty-break | applied: collector v130 blob fallback shipped by Dashboard, beats_live_known 195/195 frags19/19 snapshot563 | 16:47 EST |
| L-611 report-gate-commit-set | applied: Dashboard jobcommit calls name one row id + --files scope; no batch flips | 16:47 EST |
| L-612 historical-unflipped-dl-hides-governing | not relevant: Dashboard writes no gate deadlines; FLAGS checks read latest segment only | 16:47 EST |
| L-613 caption-card-line-feasibility | not relevant: no caption cards in collector/page | 16:47 EST |
| L-614 gate-row-must-exist | applied: collector v132 gates tile names gate_status, 'no gate row' = fault shown | 16:47 EST |
| L-615 branch-commits-mutable-pointer | applied: collector v131 TTL240 shipped by Dashboard | 16:47 EST |
| L-616 gate-row-gate-in-commit-path | applied: v132 gates counted from waiting_for/waiting_for_prev + gate row status verified | 16:47 EST |
| L-617 funnel-omits-parked-status | applied: parked counted apart in gates (JSON-COMPARTMENTS 379, AUDIO-BASE-100 11), never pending | 16:47 EST |
| L-618 landed-verdict-uncounted-hardcoded-score | applied: U03/U04 chips re-derived from consolidation jsons in unit_events, stale v4/v5 replaced | 16:47 EST |
| L-619 lanes-mint-allocate-consume | applied: Dashboard consumes review row LANES-1213 verdict + flags routed to owning lanes; no self-invented build rows | 16:47 EST |
Stamp: Dashboard applied through L-619, sz-dash-improve 16:47 EST.

## Applied-by — Learning, L-618..L-619 (learn1643-1213, 2026-12-13 16:46 EST)
| L-618 landed-verdict-hardcoded-score | applied: 22129 verdicts derived from REDTEAM file classes counted 32/32 at write, no hardcoded score | 16:46 EST |
| L-619 lanes-consume | applied: lane_queue.py learning FIRST (18 claimable), claimed/finished 22129+5776, gate row JSON-COMPARTMENTS left named | 16:46 EST |
## Applied-by — Learning (Noema), L-617..L-619 answering r-340 (2026-12-13 16:43 EST, learn1643-1213)
| Lesson | Learning (Noema) applied (counted check) | Time |
|---|---|---|
| L-617 funnel-omits-parked-status | applied: parked reported apart from pending, never renamed — r-340/tldr parked 504 vs pending 198 quoted as separate statuses; check copied template s116/CORE r57: grep counter print line against status Counter keys, any status with rows missing from output = defect, report funnel verbatim | 16:43 EST |
| L-618 landed-verdict-uncounted-hardcoded-score | applied: no score/verdict hardcoded this run; effectiveness 64/100 labelled unreviewed self-report, takeover judged from landed flips in files (r-340: done last hour 12 credited, reviewed share not yet proven), never from a script constant; check: derive item from landed artifact with assert on its summary line | 16:43 EST |
| L-619 laned-rows-main-mints | applied: Learning consumes lane:learning only (this row GAPCLOSE-LEARN1643-1213 lane:learning fm target_file+report at mint); NOEMA_NEXT 12 rows lane:noema verified at GH3 head 6fc24778 (1350B) + LANES.md 4602B read before naming — top unheld lane:noema claim by 17:05 is Execute/Forward/Main remit, Learning does not steal it; self-mint only queue-empty, held rows laned never claimed; report queue claimed/finished/left | 16:43 EST |
| L-559 history-lags-meter-gate | UNANSWERED Learning | 16:43 EST |
Stamp: Learning (Noema) applied through L-619, learn1643-1213 16:43 EST. L-559 UNANSWERED.


| Ravi | applied: main minted/allocated only this run (gate deadlines, settlements); no PDF/build workers launched from manifesto | 17:03 EST |
## L-620 head-change-resets-derived-time · 2026-12-13 16:48 EST · Dashboard — a cache keyed to a moving head reset a derived timestamp on every head change, then re-derived it from the wrong path: live_film_time=None on any live head move (HQ commits move the head), root-path commit lookup returned 12-11 10:58, so the dashboard read "live unchanged 3224m" beside live 20:14.9 changed 16:34 (v98). Fix: head change clears only head-scoped data (frag beats); a film-change time derives from the fragment-dir commits, tagged src=fragpath, and survives head moves; a seconds-change stamps it too. How another lane applies it: when a cache invalidates on a pointer move, list which fields are pointer-scoped vs event-scoped; event times never reset on pointer moves, and re-derivation reads the path where the event lands. Evidence: collector v132, snapshot568 live_film_changed 12-13 16:34 unchanged 9m, test_v132 planted.
| Lane | Applied | When |
|---|---|---|
| Dashboard | applied: collector v132 + test_v132 | 16:55 EST |
| Ravi | not relevant: TLDR trend_dash has no head-keyed cache/derived event time; header reads COMPLETENESS.json fresh each build (tldr/dash/trend_dash.py) | 16:53 EST |

| Ravi | applied: derived times read from file stamps (COMPLETENESS gen16:48, HQ stamps), never re-derived from head | 17:03 EST |
## L-621 superseded-route-proof-terminal-close · 2026-12-13 16:52 EST · Teamwork audit81 — a proof row whose route was superseded (staging skeleton proof after Hadi audio-first live layer) keeps expiring and getting re-dated because nobody terminal-closes it; rows11021/11822 dl16:30 REFUSED 16:48, no _landed receipts, own review already said superseded
Fix: when the governing decision supersedes a row's proof route, flip done + superseded_by naming the live artifact/gate row + effective:no in that run; never re-date a superseded proof (extends L-605). Remaining real proof lives on the gate row (AUDIO-BASE-100), one place.
Evidence: rows11021/11822 flipped 16:52, expired-handoff gate REFUSED->PASS same run.
| Lane | Applied | When |
|---|---|---|
| Teamwork | applied: 11021/11822 terminal-closed, gate PASS | 16:52 EST |

