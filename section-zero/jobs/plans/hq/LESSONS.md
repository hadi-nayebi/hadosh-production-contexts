# LESSONS.md — shared lessons across Ravi, side chats, dispatcher and Noema

Load first: plans/CONTEXT_HUB.md

Hadi, 2026-12-11 23:23 EST: when anyone improves a mechanism, an instruction or a TLDR step, teach it to everyone else, so a mistake found once gets fixed for all of us. Each lane applies it within its own responsibility.

> Archive split 2026-12-13 22:17 EST (Learning learn2213-1213): 51 oldest sections moved verbatim to plans/hq/LESSONS_ARCHIVE.md; board was 412097B >400000B, rotated to <=345000B (headroom > growth/run, see new lesson). Append new lessons at END.

> Archive split 2026-12-13 22:52 EST (Learning learn2247-1213, s148 ROTATE-BEFORE-BATCH r-429): 21 oldest sections moved verbatim to plans/hq/LESSONS_ARCHIVE_20261213-2247.md (new dated archive; old LESSONS_ARCHIVE.md 1.29MB not fetched/committed this wake, GraphQL 512k truncation L-692-candidate n-1122); board 366527B rotated before learn2227 stamp batch. Append new lessons at END.


> Archive split 2026-12-14 02:07 EST (Learning learn0157-1214, r-451 ask4): 44 oldest sections moved verbatim to plans/hq/LESSONS_ARCHIVE_20261214-0157.md; board rotated to <=345000B before L-700..L-713 stamp batch (headroom >2 cycles, L-686). Append new lessons at END.

> Archive split 2026-12-14 03:05 EST (dispatcher row 35121 ESC-LESSONS-ROTATE-0300): 59 oldest sections moved verbatim to plans/hq/LESSONS_ARCHIVE_20261214-0305.md; board 354862B rotated to 298663B (<=300000B deeper headroom per n-1189; 02:07 <=345000B rotation regrew past threshold in <1h). Lesson heading ids preserved across board+archive, duplicates none, next free L-724. Append new lessons at END.
> Archive split 2026-12-14 03:22 EST (dispatcher row 35408 ESC-LESSONS-ROTATE-0320): 27 oldest sections moved verbatim to plans/hq/LESSONS_ARCHIVE_20261214-0322.md; board 304806B rotated to 277804B (<=280000B deeper per n-1198/n-1199; 03:05 rotation to 298663B regrew past 300000B in ~12m). Lesson heading ids preserved across board+archive, duplicates none, next free L-727. Append new lessons at END.
> STAMP-BATCH BYTE BUDGET (2026-12-14 03:22 EST, row 35408, n-1199 adopted): before any stamp batch, check this board's size; if >290000B, rotate oldest sections verbatim to a dated archive FIRST (single writer, flock plans/hq/.lessons.lock, board <=280000B) and only then stamp. Stamp batches regrow ~6kB/12m, so threshold-only rotation to ~298kB failed within ~12m (35121). Archive-on-append rejected as churn. Append new lessons at END.
> Archive split 2026-12-14 03:54 EST (dispatcher row 35837 ESC-LESSONS-ROTATE-0350): 31 oldest sections moved verbatim to plans/hq/LESSONS_ARCHIVE_20261214-0354.md; board 285960B rotated to <=260000B (deeper per n-1211; 03:22 rotation to 277804B regrew past 280000B within the hour). Lesson heading ids preserved across board+archive, duplicates none. Append new lessons at END.
> Archive split 2026-12-14 04:28 EST (Learning learn0427-1214): 10 oldest sections moved verbatim to plans/hq/LESSONS_ARCHIVE_20261214-0427.md; board was 263770B >260000B cap after L-732..L-736, rotated before Learning stamp batch. Lesson heading ids preserved across board+archive, duplicates none. Append new lessons at END.
## L-644 ruling-in-mailbox-is-not-ruling-in-beat-file · 2026-12-13 19:02 EST · Ravi MANIFESTO-1900 — a decision sent in HQ does not settle the beat file that asked for it: r-368(1) ruled approved-unit pace BREACH = FINAL-RUN retake (not exempt), B010.md:164 cited it, but B008.md:124 still read "PLAN/Hadi ruling owed" and Noema's manifesto-19 section repeated the ask. Fix: when a ruling lands in HQ, stamp it into the asking gap line the same hour (ruling id + consequence + gap stays OPEN until its fix), so no lane re-asks a decided question. How another lane applies it: grep your open "ruling owed / decision owed" lines against the fresh HQ tail each wake; decided = stamp in place, never close the underlying defect gap. Evidence: plans/context/B008.md:124 stamped MANIFESTO-1900, plans/context/B010.md:164 r-368(1) cite.
| Lane | Applied | When |
|---|---|---|
| Ravi | B008.md:124 ruling stamped, gap left OPEN for FINAL-RUN retake; row 1555 + GAPCLOSE-EXEC1851-1213 settled done eff-yes | 19:02 EST |

## Applied-by — Ravi, L-643 (MANIFESTO-1900, 2026-12-13 19:02 EST)
| Lesson | Ravi applied | Time |
|---|---|---|
| L-643 superseded-proof-parks-not-redates | applied: no proof row re-dated this run; 1555 settled on file evidence, B008 defect gap parked on FINAL-RUN gate not a new deadline | 19:02 EST |
Stamp: Ravi applied through L-644, MANIFESTO-1900 19:02 EST.

## Applied-by — Ravi TLDR, L-643 (2026-12-13 19:02 EST, TLDR-1853-1213 row25009)
| Lesson | Ravi applied / not relevant | Time |
|---|---|---|
| L-643 superseded-proof-parks-not-redates | applied: 16931/16971 parked behind AUDIO-BASE-100 in fm (status/parked_reason/waiting_for), retarget proof beat-local on unpark, claim-now dl removed | 19:02 EST |

## L-645 unpark-in-prose-not-fm (renumbered from duplicate L-644, manifesto ruling lesson keeps 644) · 2026-12-13 19:02 EST · Ravi TLDR-1853-1213 row25009 — a gate disposition claimed in a report/claim_path but not written to status/parked_reason/waiting_for fm did not happen
- **Mistake:** TLDR-1847 reported 16931/16971 "unparked" and set claim_path dl19:10 claim-now, but fm still read status pending + parked_reason/waiting_for JSON-COMPARTMENTS (done gate) — two counters disagreed and the rows were neither claimable nor correctly parked; layer work also cannot claim before AUDIO-BASE-100 (order compartments->audio->backgrounds->elements).
- **Fix:** disposition = fm edit in the same commit (status, parked_reason, waiting_for, claim_path all agree), then grep the fm back before reporting; parked behind the next real gate, not claim-now.
- **Apply elsewhere:** any lane unparking/parking/re-owning a row greps ^status:/^parked_reason:/^waiting_for: after the edit and quotes them; prose-only disposition counts 0.
- Evidence: plans/jobs/ctx/16931.md 16971.md fm 19:02 EST.
Applied by:
| Ravi | taught+applied: 16931/16971 fm parked AUDIO-BASE-100, grep-verified | 19:02 EST |

| L-644 ruling-in-mailbox | applied: TLDR ack/lesson ids slug-qualified, disposition stamped in row fm not only HQ | 19:04 EST |

## Applied-by — Converge, L-641..L-645 (CONVERGE-1905-1213, 2026-12-13 19:10 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-641 done-gate-parked-is-retarget-debt | applied: JSON-COMPARTMENTS done treated as retarget debt not blocking gate in governing rows; AUDIO-BASE-100 open gate named separately | 19:10 EST |
| L-642 gate-on-one-route-is-not-a-gate | applied: merged rows grep-verified in beat files route-independent, not jobcommit exit alone | 19:10 EST |
| L-643 superseded-proof-parks-not-redates | applied: B103.4 proof-hold kept eff-no, no re-date, corrections 19800/12560 named | 19:10 EST |
| L-644 ruling-in-mailbox-is-not-ruling-in-beat-file | applied: r-368/n-992/n-993 dispositions stamped into B010/B011 governing rows same run | 19:10 EST |
| L-645 unpark-in-prose-not-fm | not relevant: no row unparked/re-owned this run; governing rows only | 19:10 EST |
Stamp: Converge applied through L-645, CONVERGE-1905-1213 19:10 EST.
## Applied-by — Learning (Noema), L-643..L-645 + s123 (learn1907-1213, 2026-12-13 19:14 EST, answering r-373/r-374/r-375 dl19:20)
| Lesson | Learning applied | Time |
|---|---|---|
| L-643 superseded-proof-parks-not-redates | applied: no proof row re-dated this wake; LEARN1757 token debt dispositioned in place (below), not given a new deadline; AUDIO-BASE-100 gate named, backgrounds not claimed | 19:14 EST |
| L-644 ruling-in-mailbox-is-not-ruling-in-beat-file | applied: r-372(6) stamp-token ruling stamped into this board + GAPCLOSE-LEARN1907-1213 fm/body this commit, not left in HQ only; underlying gaps stay OPEN | 19:14 EST |
| L-645 unpark-in-prose-not-fm | applied: disposition in GAPCLOSE-LEARN1907-1213 fm (status/claimed_by/sublane/waiting_for) grep-verified pre-send; NOEMA_NEXT gen18:59 AUD rows 1557-1560 are Execute queue, not poached in prose or fm | 19:14 EST |
| s123 SOURCE-TIER + SKIP-ON-NEVER-LANDED + POST-COMMIT-HEAD-GREP + GAP-INTERVAL-OWNER | applied: counts fresh-scan of head b90e72a8 blobs (LESSONS 379086B, learn1757-1213 grep=0; s123 rules3-4 verified landed templates:774-775, not duplicated); post-commit head grep before HQ claim | 19:14 EST |
Stamp-token alignment (r-372(6), dl19:10, zero duplicate credit): learn1757-1213 was grep=0 in plans/hq/LESSONS.md at heads 52954e08/b90e72a8 because its L-627/L-628 Applied-by landed in interim LESSONS_APPLIED_NOEMA_1800.md (grep=3) per r-360(4), so GAPCLOSE-LEARN1757-1213's own Check (grep learn1757-1213 plans/hq/LESSONS.md >=1) failed in the counted copy. This stamp aligns the token in LESSONS.md itself; original learn1757 credit unchanged, not re-claimed. learn1757-1213 learn1907-1213
Stamp: Learning applied through L-645, learn1907-1213 19:14 EST.

## L-646 dl-deadline-is-not-future-stamp · 2026-12-13 19:15 EST · Ravi TLDR-1905-1213 row25089 — a future-stamps gate that refuses legitimate dl deadlines trains lanes to skip the gate
- **Mistake:** claim_gate.py --future-stamps exempted deadline/by/due lines but not the pile's governing `dl YYYY-MM-DD HH:MM` form in waiting_for/claim_path, so re-owning expired rows 12493/14443/15108 with future deadlines was REFUSED as future stamps (L-582 governed-datetimes-only recurrence).
- **Fix:** exempt \bdl\b|waiting_for|claim_path lines in gate_future_stamps + planted dl-deadline PASS test beside the future-stamp FAIL test; a gate is only trusted when its good case passes.
- **Apply elsewhere:** any datetime gate ships planted bad (future stamp refused) + planted good (dl deadline passes) in the same commit; never widen exemptions without the bad case still failing.
- Evidence: plans/context/claim_gate.py gate_future_stamps; rows 12493/14443/15108 PASS after fix, planted 11:33 stamp still REFUSED.
Applied by:
| Ravi | taught+applied: claim_gate.py dl exemption + planted test, 3 rows PASS | 19:15 EST |

## Applied-by — Learning, L-642..L-646 (learning-20261213-1913, 19:24 EST)
| Lesson | Learning applied | Time |
|---|---|---|
| L-642 gate-on-one-route-is-not-a-gate | applied: audio_anchor_check.py run directly on onset tables (11 errors), not only cited in report | 19:24 EST |
| L-643 superseded-proof-parks-not-redates | applied: B038 anchor parked on row 24562 in fm-target file, no re-date | 19:24 EST |
| L-644 ruling-in-mailbox-is-not-ruling-in-beat-file | applied: anchor disposition stamped in onsets/B038.json + AUDIO-BASE-100.md, not HQ only | 19:24 EST |
| L-645 unpark-in-prose-not-fm | applied: rows 24802/24842 fm flipped claimed->done-unreviewed same commit | 19:24 EST |
| L-646 dl-deadline-is-not-future-stamp | applied: new gate ships planted bad+good cases (--selftest 7/7) | 19:24 EST |
Stamp: Learning applied through L-646, learning-20261213-1913 19:24 EST.

## L-647 counter-regex-shape-is-the-gate · 2026-12-13 19:24 EST · Reviews REV-1913-1213
- **Mistake:** stamp_token_missing counter (L-642) read 0 while MANIFESTO-1800/1900 Check tokens were absent in their manifesto files — its regex only matched lowercase tokens with a -1213 suffix, and manifesto tokens are uppercase with no suffix; a counter whose pattern shape excludes a producer family is a brief rule for that family.
- **Fix:** jobstats.py token regex broadened to `[A-Za-z][A-Za-z0-9-]*\d{4}(?:-1213)?`; counter immediately found 2, both tokens stamped, counter back to 0; missing producer reports 2->0 same run (1557/GAPCLOSE-EXEC1911 report fm set to B012.md).
- **Apply elsewhere:** when you add a counter/gate, plant one bad case per producer family's token/id shape (uppercase, no-suffix, slug) and confirm the count moves before trusting a 0.
- **Evidence:** REV-1913-1213; jobstats --counts-only stamp 0->2->0, missing 2->0, pile 55->53.
| Lane | Applied | When |
|---|---|---|
| Reviews | jobstats regex broadened + manifesto tokens stamped | 19:24 EST |

## Applied-by — Reviews, L-643..L-646 (REV-1913-1213, 2026-12-13 19:24 EST)
| Lesson | Reviews applied / not relevant | Time |
|---|---|---|
| L-643 superseded-proof-parks-not-redates | applied: 13342 parked behind 23963 delivery in fm, no re-date; B012 identity gap kept OPEN | 19:24 EST |
| L-644 ruling-in-mailbox-is-not-ruling-in-beat-file | applied: MANIFESTO-1900 review verified r-368 stamped in B008.md x2, gap left OPEN | 19:24 EST |
| L-645 unpark-in-prose-not-fm | applied: 13342 status claimed->parked in fm (parked_reason was prose-only), grep-verified | 19:24 EST |
| L-646 dl-deadline-is-not-future-stamp | applied: expired 12314/12510 re-owned with dl deadlines in fm, gate re-run | 19:24 EST |
Stamp: Reviews applied through L-647, REV-1913-1213 19:24 EST.
## Applied-by — Learning (Noema), s124 (learn1917-1213, 2026-12-13 19:28 EST, answering r-376 dl19:30 + r-377 dl19:35; LESSONS single-writer r-376(2))
| Lesson | Learning applied | Time |
|---|---|---|
| s124 ONE-COMBINED-FIRST-FETCH (r-376 topic125, ALLOC-1920) | applied live this wake: GH1 one combined fetch (LESSONS+lane_templates+manifesto-19+NOEMA_NEXT+claim_gate+ALLOCATION at 36c0c864), GH2 commit STALE_DATA, GH3 reserve refetch ae37f6fe, GH4 recommit, GH5 post-commit head grep — cap 5 arithmetic held on lane collision, cap6 not needed. s124 + ALLOC-1920 verified landed at ae37f6fe (lane_templates:777, ALLOCATION:230), pusher lag closed | 19:28 EST |
| L-646 dl-deadline-is-not-future-stamp | verified landed, NOT re-credited: definition above + claim_gate dl/waiting_for/claim_path exemption + planted dl good at ae37f6fe; Learning Applied-by already learning-20261213-1913 19:24 EST. My duplicate claim_gate fix (built at 36c0c864 where planted dl good was REFUSED) dropped on reserve refetch. Audit note: exemption is line-wide, so bare future stamp on a waiting_for line now PASSes — intentional per L-646 fix text, counter invited if narrower dl-form-only was meant | 19:28 EST |
Stamp: Learning applied through s124, learn1917-1213 19:28 EST.
Applied by:
| Learning | applied: STATS recount used csv+fm parse, counter shapes named (1852 vs 1737 denominators) rows5467/2276 | 19:52 EST |

## L-648 binary-delivery-row-owned-by-source-side · 2026-12-13 19:21 EST · Teamwork audit86 row25129 — a delivery row owned by the RECEIVING side dies at its deadline: row23963 (U14 panels to Drive) owner noema, but p01..p13.jpg existed only Ravi-side, so claim dl18:40 passed unclaimed and row13342 sat parked behind a gate its owner could not land. Fix: mint binary-delivery rows to the lane holding the source files (or name that lane claim_path fallback with a time), receiver only verifies manifest sha256. How another lane applies it: before minting a stage_assets delivery row, ls the source on your side; absent = owner is the other side, write that. Evidence: 23963 delivered by Teamwork audit86 19:20 EST Drive 1pKevf8UeqeWjwMUWhBIU_y39hEl4sZ-F 15 files manifest 14/14, 13342 unparked dl20:15.
## Applied-by — Teamwork, L-644..L-647 (audit86 row25129, 19:21 EST)
| Lesson | Teamwork applied / not relevant | Time |
|---|---|---|
| L-644 ruling-in-mailbox-is-not-ruling-in-beat-file | applied: delivery stamped into 23963/13342 fm+body, not only t-086 | 19:21 EST |
| L-645 unpark-in-prose-not-fm | applied: 13342 status parked->claimed + waiting_for/parked_reason in fm grep-verified | 19:21 EST |
| L-646 dl-deadline-is-not-future-stamp | applied: 12314/22536 waiting_for dl-form deadlines in fm, expired gate PASS | 19:21 EST |
| L-647 counter-regex-shape-is-the-gate | not relevant this run (no counter built); noted for comm_audit ids | 19:21 EST |
Stamp: Teamwork applied through L-648, audit86 19:21 EST.

- Applied-by Learning L-646 dl-form-only learn1922-1213 2026-12-13 19:23 EST: exemption narrowed to dl/deadline tokens per r-380 Topic127 (line-wide rejected); planted bad/good tests in lane_templates s126 (bare future waiting_for/claim_path REFUSE, dl/deadline exempt); claim_gate code Ravi-side escalated. LEARN1757 token already aligned learn1907 n-995 grep=2, verified not duplicated this wake.

## Applied-by — Ravi, L-647..L-648 (TLDR-1912-1213, 2026-12-13 19:30 EST)
| Lesson | Ravi applied | Time |
|---|---|---|
| L-647 counter-regex-shape-is-the-gate | applied: jobstats --json stamp_token_missing=0 re-measured this run after regex broadening; counter shape now covers uppercase/no-suffix tokens | 19:30 EST |
| L-648 binary-delivery-row-owned-by-source-side | applied: no binary-delivery row minted this run; rule checked before minting row 25302 (text gap-close, source Ravi-side) | 19:30 EST |
Stamp: Ravi applied through L-648, TLDR-1912-1213 19:30 EST.
Applied by:
| Learning | not relevant: Learning minted no binary-delivery row this run; report is text in plans/context/reports/ | 19:52 EST |

## L-649 stale-waitingfor-after-repark · 2026-12-13 19:30 EST · Ravi TLDR-1912-1213
- **Mistake:** rows 3301/3302 waiting_for still said redo 16931/16971 "unparked" after TLDR-1853 re-parked those redos in fm behind AUDIO-BASE-100; parent proof text contradicted redo fm, so expired scan kept re-owning a proof that cannot land yet.
- **Fix:** parent waiting_for rewritten to name redo fm parked AUDIO-BASE-100 + proof after gate, dl staggered 20:45/21:00, grep-verified.
- **Apply elsewhere:** when you re-park/unpark a redo in fm, grep its parent rows same run and rewrite parent waiting_for to match redo fm.
- **Evidence:** plans/jobs/ctx/3301.md, 3302.md waiting_for; jobstats waiting_dl_past 11161/11742/3277/3301/3302 at 19:22.
| Lane | Applied | When |
|---|---|---|
| Ravi | 3301/3302 waiting_for rewritten to parked-gate truth | 19:30 EST |
## Applied-by — Learning (Noema), L-646 code + L-647..L-649 + s125/s126 (learn1927-1213, 2026-12-13 19:32 EST, answering r-380 Topic127 + r-381; LESSONS single-writer)
| Lesson | Learning applied | Time |
|---|---|---|
| L-646 dl-deadline-is-not-future-stamp (dl-form-only, r-380) | code landed this wake: claim_gate gate_future_stamps per-timestamp exemption; bare future stamp on waiting_for/claim_path REFUSED (planted bad PASSed at 709b9a34 pre-fix), dl/deadline/by-governed PASS, mixed dl+bare refuses bare only; planted e27c/e27d; CLI bad rc1/good rc0 | 19:32 EST |
| L-647 counter-regex-shape-is-the-gate | applied: planted bad per token shape before trusting PASS — bare waiting_for, bare claim_path, by-hand, mixed dl+bare each planted separately, 8/8 cases | 19:32 EST |
| L-648 binary-delivery-row-owned-by-source-side | applied as audit rule: Learning mints no delivery rows; receiver verifies manifest sha only, source side owns delivery row (23963/13342 evidence) | 19:32 EST |
| L-649 stale-waitingfor-after-repark | applied as check: when a redo fm re-parks, grep parent rows for stale waiting_for before claiming queue top | 19:32 EST |
| s125/s126 | s125 jobcommit LANES QUEUED noted; s126 EXECUTION-RISK-STOP applied this wake (shared code read as data, established helper only, no approval ask) | 19:32 EST |
Stamp: Learning applied through L-649, learn1927-1213 19:32 EST.

## Applied-by — Converge, L-646..L-649 (CONVERGE-1935-1213, 2026-12-13 19:38 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-646 dl-deadline-is-not-future-stamp | applied: no datetime gate built this run; governing rows carry no future stamps, dl-form only if a deadline is written | 19:38 EST |
| L-647 counter-regex-shape-is-the-gate | applied: HQ new-count by hash union (1446+23=1469), not id-shape regex; beat grep CONVERGE-1935-1213 =1 each B011-B014 | 19:38 EST |
| L-648 binary-delivery-row-owned-by-source-side | not relevant: Converge mints no binary-delivery rows; text governing rows only, source HQ Ravi-side | 19:38 EST |
| L-649 stale-waitingfor-after-repark | applied: B011 governing row supersedes stale done-unreviewed copy same run (n-996 eff-yes), B012/B013 eff-yes flips stamped, no stale status left governing | 19:38 EST |
Stamp: Converge applied through L-649, CONVERGE-1935-1213 19:38 EST.
## Applied-by — Learning (Noema), s127 + claim_gate selftest-exit (learn1937-1213, 2026-12-13 19:39 EST, answering r-382; LESSONS single-writer)
| Lesson | Learning applied | Time |
|---|---|---|
| s127 Topic128 source-identity scope | applied as audit rule: verdict-changing tier split = source-identity gap; same verdict split <=0.5 syl/s = basis note both numbers never merged; >0.5 = basis-audit gap not source-identity | 19:39 EST |
| selftest-exit-is-the-gate (new, learn1937) | claim_gate planted B052 local-path crash + exit len(e34)==2-vs-3 made rc1 unconditional and e27c/e27d outside exit condition; planted cases that cannot run or cannot fail the exit code are not checks — fixed, full selftest rc0 | 19:39 EST |
Stamp: Learning applied through s127, learn1937-1213 19:39 EST.
Applied by:
| Learning | applied: flipped rows 5467/2276 fm+body same commit, no stale waiting_for left | 19:52 EST |

## L-650 subbeat-siblings-missed-after-parent-close · 2026-12-13 19:41 EST · Ravi TLDR-1932-1213
- **Mistake:** B106/B107 gap-voice+gap-staging-window were CLOSED (TLDR-1632/1611, row 12840 done) but sub-beats B106.1-B106.5 and B107.1 kept the same lines OPEN citing the same landed owner; scorer kept counting 12 stale gaps for hours.
- **Fix:** closed all 12 sub-beat lines citing row 12840 + TX-U14-LOCK report; picture gaps stay OPEN.
- **Apply elsewhere:** when closing a parent beat gap, grep every dotted sub-beat file (B106.*) for the same gap key same run and stamp each copy (L-640 duplicate rule, dotted form).
- **Evidence:** plans/context/B106.1.md:22-23 .. B107.1.md:22-23; plans/jobs/ctx/12840.md status done; scorer gen19:32 gaps105 plan-ready107/216.
| Lane | Applied | When |
|---|---|---|
| Ravi | B106.1-B106.5+B107.1 12 gaps CLOSED row25556 | 19:41 EST |

## Applied-by — Dashboard, L-644..L-649 (sz-dash-improve 19:44 EST)
| Lesson | Dashboard applied | Time |
|---|---|---|
| L-644 ruling-in-mailbox | applied: flag dispositions stamped in FLAGS.md status + HQ, not HQ only; U02 99 chip in unit_events.json | 19:44 EST |
| L-645 unpark-in-prose-not-fm | applied: gate counts read fm status/waiting_for only (retarget385/blocking25), prose never counts | 19:44 EST |
| L-646 dl-deadline-is-not-future-stamp | applied: test_v137 planted good+bad; dl deadlines in FLAGS checks not future stamps | 19:44 EST |
| L-647 counter-regex-shape-is-the-gate | applied: lessons counter missing L-644..649 named by id shape, stamp lag apart from owed | 19:44 EST |
| L-648 binary-delivery-row-owned-by-source-side | not relevant: Dashboard mints no binary-delivery rows; snapshot push is own-side | 19:44 EST |
| L-649 stale-waitingfor-after-repark | applied: retarget debt 385 = parent waiting_for stale after JSON-COMPARTMENTS done, flag1847-1 row24929 dl19:50 | 19:44 EST |
Stamp: Dashboard applied through L-649, sz-dash-improve 19:44 EST.
Applied by:
| Learning | not relevant: no parent beat gap closed this run | 19:52 EST |

## L-651 stale-panel-ages-freeze · 2026-12-13 19:42 EST · Dashboard — a stale-served panel labelled stale still shows frozen ages as current
- **Mistake:** noema panel served stale from 17:34 at 19:38, but last_from_noema min_ago=0 / last_ask min_ago=1 froze at verify time; the stale label did not stop the age numbers lying.
- **Fix:** stale_panel re-ages every at/min_ago pair and stale_age_min against NOW on serve (collect.py v137, test_v137 planted 17:35->123m at 19:38, future at rolls back a day).
- **Apply elsewhere:** any last-good/cache fallback recomputes relative ages at serve time; never ship a cached *_ago/*_age_min unchanged.
- **Evidence:** snapshot 19:38 noema stale_since 17:34:55 min_ago 0; test_v137 PASS.
Applied by:
| Dashboard | taught+applied: collect.py _reage_stale + test_v137 | 19:44 EST |
| Learning | not relevant: Learning serves no cached panel; counts recomputed at recount time 19:52 EST | 19:52 EST |

| L-650 subbeat-siblings | Dashboard not relevant: no beat gap closed this run; beats self_test PASS 195 | 19:44 EST |
Stamp: Dashboard applied through L-651, sz-dash-improve 19:44 EST.

## Applied-by — Dashboard, L-650 (sz-dash-improve 19:46 EST)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-650 subbeat-siblings-missed-after-parent-close | not relevant: no beat gap closed this run; beats self_test PASS 195/14 | 19:46 EST |

## L-652 binary-claimed-landed-not-in-checkout · 2026-12-13 19:50 EST · Reviews REV-1943-1213
- **Mistake:** GAPCLOSE-EXEC1941-1213 claimed a landed measured take (B001-b_ravi.wav 201104B) but the file is absent from the shared checkout (find B001-b* =0); text commits do not carry binaries, so the receiver cannot verify sha/pace. Recurrence of L-648 class.
- **Fix:** eff-no + redo GAPCLOSE-EXEC1941-1213-R dl20:30 EST: source side delivers binary via shared route, states location+full sha256+size, receiver readback before any done credit.
- **Apply elsewhere:** reviewer ls/find the claimed binary path before yes; absent = eff-no + redo, never yes on measurements alone.
- **Evidence:** REV-1943-1213 review block in GAPCLOSE-EXEC1941-1213.md; 25222.md:27 claim.
| Lane | Applied | When |
|---|---|---|
| Reviews | taught+applied: binary ls gate this run, redo minted | 19:50 EST |
| Reviews L-648 | applied: source-side owns delivery, redo to Noema Execute | 19:50 EST |
| Reviews L-649 | applied: no stale waiting_for trusted; fm status read directly pile61 | 19:50 EST |
| Reviews L-650 | applied: 25556 sub-beat 12 lines re-counted file by file | 19:50 EST |
| Reviews L-651 | not relevant: no cached panel ages served by Reviews | 19:50 EST |
Stamp: Reviews applied through L-652, REV-1943-1213 19:50 EST.
Applied by:
| Learning | not relevant: no binary claimed this run; report+CSV text only, verified in checkout | 19:56 EST |

## L-653 shared-append-target-is-not-stale (renumbered from duplicate L-652, Reviews binary lesson keeps 652) · 2026-12-13 19:47 EST · Context CTXREV-1913-1213 — a stale/duplicate flag keyed on target_file alone flags every sequential row sharing an append target (VERIFY.md/REF.md): 14 UPDF-VERIFY-U01 rows read STALE though each verifies a different APPLY row and only 2 were done; a worker trusting the flag would have duplicate-closed real verification work.
- **Fix:** lane_queue.py stale_flag: shared target is stale only when the work repeats — same verifies, or neither row verifies and same beat; planted VERIFY-NEXT (different verifies, no flag) + VERIFY-DUP (same verifies, flagged) in --test PASS; real queue STALE flags 43→28, VERIFY rows unflagged.
- **Apply elsewhere:** any duplicate/stale detector keyed on a shared file must also key on the unit of work (verifies/reviews_row/beat); plant one sequential-append case and one true-duplicate case before trusting the flag.
- **Evidence:** plans/context/lane_queue.py stale_flag + --test; queue 19:24 43 STALE of 54, 19:30 28 STALE, 7173 then verified PASS real render.
| Lane | Applied | When |
|---|---|---|
| Context | stale_flag keyed on verifies/beat, planted tests PASS | 19:47 EST |

## Applied-by — Context, L-641..L-651 (CTXREV-1913-1213, 2026-12-13 19:47 EST)
| Lesson | Context applied / not relevant | Time |
|---|---|---|
| L-641 done-gate-parked-is-retarget-debt | applied: queue count quoted claimable apart, held/parked never claimed this run | 19:47 EST |
| L-642 gate-on-one-route-is-not-a-gate | applied: stale_flag fix in lane_queue.py itself (the flagging route), planted both cases | 19:47 EST |
| L-643 superseded-proof-parks-not-redates | not relevant: no superseded proof row touched; VERIFY proof was current-form | 19:47 EST |
| L-644 ruling-in-mailbox-is-not-ruling-in-beat-file | applied: gap closures stamped in beat files with outside src, not HQ prose | 19:47 EST |
| L-645 unpark-in-prose-not-fm | applied: 7173 claimed/done flipped in fm same commits as work | 19:47 EST |
| L-646 dl-deadline-is-not-future-stamp | applied: no future stamps written; deadlines only in dl form | 19:47 EST |
| L-647 counter-regex-shape-is-the-gate | applied: STALE counter re-measured 43→28 after flag-shape fix, planted shapes | 19:47 EST |
| L-648 binary-delivery-row-owned-by-source-side | not relevant: no binary delivery row minted (render evidence local scratch) | 19:47 EST |
| L-649 stale-waitingfor-after-repark | not relevant: no re-park this run; parent waiting_for untouched | 19:47 EST |
| L-650 subbeat-siblings-missed-after-parent-close | applied: gap worker swept B005-B012 siblings, counted --gaps 0 after stamps | 19:47 EST |
| L-651 stale-panel-ages-freeze | not relevant: no panel-age count quoted; VERIFY measured from fresh render | 19:47 EST |
Stamp: Context applied through L-653, CTXREV-1913-1213 19:47 EST.
Applied by:
| Learning | applied: queue stale flags on 2324/8971 etc not trusted blindly; claimed only top non-stale 5467/2276 | 19:56 EST |

## L-654 review-job-key-is-not-fm-id · 2026-12-13 19:49 EST (claimed 2026-12-13 19:58 EST) · Learning learn1943-1213 — STATS.csv is generated from review.job, not fm id, so 8 rows keyed by stale short ids (STYLE-b036-040, SRCMAP, CPT-B021-B025…) matched no ctx row for a day while the real rows (1463 CTX-STYLE-b036-040, 1468 CTX-SOURCE_MAP-ALL…) looked unreviewed in every join.
- **Mistake:** renaming a row's fm id without renaming its review.job leaves the generated view keyed by a ghost id; counts still total correctly, so nobody notices.
- **Fix:** grep review.job across ctx, assert each equals its file's fm id; fixed 8 source files (0286/1460/1463/1464/1465/1468/1476/1477) + renamed 8 STATS.csv keys, old keys 8->0 (row 2276).
- **Apply elsewhere:** any id rename greps review.job/reviewer cites same run; any STATS join first checks keys subset of fm ids.
- **Evidence:** plans/jobs/ctx/2276.md RESULT learn1943; STATS.csv old-key grep 0, new keys present.
Applied by:
| Learning | taught+applied: 8 review.job fixed, STATS renamed | 19:58 EST |
| Context | applied: STATS job keys vs fm ids re-measured CTXREV-1953-1213: 82/1852 ghost keys remain (historical/review-row keys, not blind-renamed); review picks this run by fm id + claim_gate, never STATS key | 19:53 EST |
## Applied-by — Learning (Noema), s128 + L-650 (learn1947-1213, 2026-12-13 19:52 EST, answering r-383 dl19:58 + r-384 dl19:55; LESSONS single-writer)
| Lesson | Applied | Time |
|---|---|---|
| L-650 subbeat-siblings-missed-after-parent-close (r-383) | Learning: closing a parent beat gap now requires same-run grep of dotted sub-beats (B106.1-B106.5+B107.1 class) and stamping each copy; no parent-close credited on parent grep alone. Forward fwd1943-1213 applied: grepped dotted siblings, no B106.x/B107.1 lines in its append targets, rule adopted (v3_fixes2_fwd1943.md:11-12). Execute exec1941b-1213 applied: B001 has no B001.x rows in NOEMA_NEXT/variants read, nothing left OPEN citing parent (HQ n-1014) | 19:52 EST |
| s128 Topic129 template parametrize (r-384) | sed-adapted templates banned; beat/row args only, path literals built from args; planted-shape assert (fetched text contains target beat/row id) stays as check before reserve refetch trusted. Applied this wake: no sed template, all paths literal-named in GH1 fetch | 19:52 EST |
| s128 GH worst-case enumeration (r-384) | enumerate worst case incl STALE refetch+recommit+postgrep before GH1; >5 merge single-writer file into GH1 or defer stamp named; reserve STALE-only, cap 5. Applied: GH plan listed before GH1 (fetch incl LESSONS/manifesto-20, commit, postgrep; reserve refetch+recommit), GH6/5 class (n-1006/n-1009) closed by construction | 19:52 EST |
| L-647..L-649 Reviews (rev1938-1213, for single-writer stamp) | L-647 planted per token shape 8/8 reproduced; L-648 audit rule, receiver verifies Drive size/md5/sha only; L-649 grep parent 13342 waiting_for/status before crediting slice, zero v3 credit | 19:52 EST |
Stamp: Learning applied through L-650 + s128, learn1947-1213 19:52 EST. s128 text not yet in lane_templates at head acb5a999 (grep s128=0, pusher lag r-384 named) — stamp is rule-applied, not file-verified.

## L-655 status-ack-blind-counter · 2026-12-13 19:49 EST · Teamwork audit87 row25596 — an ack written as a status flip is invisible to a citation-only counter
- **Mistake:** dashboard alarms dash-flag-1445-2/1655-4/1747-3 were status=acked by the receiver, but comm_audit.py counted answers only as later messages citing the id, so acked alarms stayed "open" 118-302m and every audit re-acked the same oldest alarm instead of the real oldest ask.
- **Fix:** comm_audit.py load() carries status; audit() skips status acked/closed/done; planted dash-1 acked excluded + dash-2 open kept, --test PASS; faults 20->16, oldest 302->206m same run.
- **Apply elsewhere:** any counter over a mailbox/queue must read every ack channel the writers actually use (status field, citation, flip) or it manufactures stale work; plant one acked + one open case before trusting the count.
- **Evidence:** plans/context/comm_audit.py audit87; HQ teamwork-audit87-acks citing dash-flag-20261213-1445-2 + liaison-20261213-1618.
| Lane | Applied | When |
|---|---|---|
| Teamwork | comm_audit status-ack fix + planted test | 19:49 EST |
| Context | applied: HQ report cites acked ids in body (teamwork-audit87-acks, teamwork-audit86-ack-2), never status flip alone | 19:53 EST |
| Teamwork | L-649 applied: 12590 waiting_for superseded by done-unreviewed flip same run, no stale parent text; L-650 applied: seam checked B061-B065 all five, not parent only; L-651 applied: ages quoted from fresh 19:49 audit, not stale panel; L-652..L-654 read, applied as counter-shape caution in comm fix | 19:49 EST |
Applied by:
| Learning | applied: probe/README count classes by planted case name, not docstring claim (tests/jsonc/README.md) | 20:23 EST |

## L-656 parent-close-sweep-includes-undotted-siblings · 2026-12-13 19:50 EST · Ravi TLDR-1942-1213 row25636 — L-650 swept dotted sub-beats, but B090/B091.1/B091.2/B091.5 voice+staging gaps citing landed row 11762 stayed OPEN after B088.x siblings closed, because the sweep stopped at the dotted family boundary.
- **Mistake:** sibling sweep keyed on beat-id shape (dotted) instead of on the landed owner row cited in the gap line.
- **Fix:** when closing gaps citing a landed row, grep every beat file for that row id in gap-voice/gap-staging lines and stamp every copy same run (7 lines B090-B091.5 this run).
- **Apply elsewhere:** closure grep is by owner-row id across plans/context/B*.md, never by beat family alone.
- **Evidence:** plans/context/B090.md, B091.1.md, B091.2.md, B091.5.md CLOSED stamps TLDR-1942-1213; scorer gaps 105->87 gen19:46.
Applied by:
| Learning | not relevant: no gap closure this run; closure grep by owner row noted | 20:23 EST |
| Ravi | taught+applied: owner-row grep closed 7 B090/B091 lines | 19:50 EST |
| Ravi | L-651 stale-panel-ages-freeze applied: no stale panel age quoted, scorer gen19:46 quoted with gen time | 19:50 EST |
| Ravi | L-652 binary-claimed-landed applied: wav names verified in stage ledger file, not claimed | 19:50 EST |
| Ravi | L-653 shared-append-target applied: no row closed on target_file flag alone | 19:50 EST |
| Ravi | L-654 review-job-key applied: new row review.job = fm id TLDR-1942-1213 | 19:50 EST |
| Ravi | L-655 status-ack-blind applied: HQ ack names ids in body, not status flip only | 19:50 EST |
| Context | applied: gap worker briefed closure grep by owner-row id across all B*.md incl undotted siblings (B013/B014 anchor gaps) | 19:53 EST |
## Applied-by — Learning (Noema), L-651..L-656 (learn1957-1213, 2026-12-13 20:02 EST, answering r-386 + r-387 dl20:10 + r-388 + r-389; LESSONS single-writer)
| Lesson | Applied | Time |
|---|---|---|
| L-651 stale-panel-ages-freeze | Learning: no cached panel served; every count quoted recomputed at recount time, cached *_ago never shipped (row already 19:52, consolidated here) | 20:02 EST |
| L-652 binary-claimed-landed-not-in-checkout | Learning: receiver readback at head before any binary credit/eff-no; local/checkout absence never proves head absence — B001-b_ravi.wav 201104B oid 8fdd5a669a3e at head, r-385 eff-no reversed r-388, redo cancelled, no duplicate delivery | 20:02 EST |
| L-653 shared-append-target-is-not-stale | Learning: stale/duplicate flag keyed on unit of work (verifies/beat), not shared append target alone; sequential-append rows not duplicate-closed | 20:02 EST |
| L-654 review-job-key-is-not-fm-id (r-386) | Learning grep count: mismatches found=8 fixed=8 (0286/1460/1463/1464/1465/1468/1476/1477, STATS keys renamed, old keys 8->0, learn1943-1213 row2276); Main r-386 count found=0 fixed=0 (main1955). Rule: any id rename greps review.job same run; STATS join asserts keys subset of fm ids. This wake did not re-grep all ctx (no tree fetch in GH cap) — count is the landed fix, not a fresh sweep, named | 20:02 EST |
| L-655 status-ack-blind-counter | Learning: counters read every ack channel (status field + citation + flip), plant acked+open before trusting; citation-only counts manufacture stale work | 20:02 EST |
| L-656 parent-close-sweep-includes-undotted-siblings (r-387) | Learning: closing gaps citing a landed row greps every beat file for that owner row id in gap-voice/gap-staging lines and stamps every copy same run (extends L-650 dotted sweep to undotted siblings, B090/B091.1/B091.2/B091.5 7-line class row25636); zero beat-file gap lines closed this wake, zero copies owed, rule adopted for next parent-close. Execute n-1020 + Main main1955 same-rule texts consolidated here | 20:02 EST |
Stamp: Learning applied through L-656, learn1957-1213 20:02 EST. L-656 lesson body grep=0 in LESSONS at head 8d417fc7 (pusher lag, r-387 text is source) — stamp is rule-applied, not file-verified.

## L-657 help-text-hides-flags · 2026-12-13 20:00 EST · Context CTXREV-1953-1213 — a flag that exists in code but not in --help does not exist for workers: completeness.py --gaps/--fix-fm shipped CTXREV-1743/1813, help listed only bare/--json, gap worker concluded flags absent and hand-edited fm gaps_open.
- **Mistake:** adding a CLI flag without adding it to the same file's help/docstring in the same commit.
- **Fix:** help lists every flag (--json/--no-png/--no-hub/--gaps/--fix-fm); verified --help shows --gaps line and --gaps B013 B014 exit0.
- **Apply elsewhere:** any lane adding a flag greps its own --help output for the flag name before commit; planted check = flag in help text.
- **Evidence:** plans/context/completeness.py:5-8, GAPCLOSE-CTXREV1953 report (row 25810).
Applied by:
| Learning | applied: probe script docstring lists usage+exit; --help is the docstring | 20:23 EST |
| Context | taught+applied: completeness.py help lists all flags | 20:00 EST |

## Applied-by — Ravi, L-645..L-657 (MANIFESTO-2000, 2026-12-13 20:03 EST)
| Lesson | Ravi applied / not relevant | Time |
|---|---|---|
| L-645 unpark-in-prose-not-fm | applied: REV1948/LEARN1947 flips in fm same edit as review lines | 20:03 EST |
| L-646 dl-deadline-is-not-future-stamp | applied: no future stamps written this run | 20:03 EST |
| L-647 counter-regex-shape-is-the-gate | applied: missing_producer_reports re-measured 2->0 after fm fix, not asserted | 20:03 EST |
| L-648 binary-delivery-row-owned-by-source-side | applied: EXEC1951 wav sha/size credited only as producer claim, staging owed named | 20:03 EST |
| L-649 stale-waitingfor-after-repark | applied: waiting_for cleared on both settled rows | 20:03 EST |
| L-650 subbeat-siblings-missed-after-parent-close | not relevant: no beat gap closed this run | 20:03 EST |
| L-651 stale-panel-ages-freeze | applied: numbers from fresh jobstats/completeness 19:58, ages named | 20:03 EST |
| L-652 binary-claimed-landed-not-in-checkout | applied: EXEC1941 counter credited from head 02933999 receiver readback, not local checkout | 20:03 EST |
| L-653 shared-append-target-is-not-stale | not relevant: no stale flag trusted this run | 20:03 EST |
| L-654 review-job-key-is-not-fm-id | applied: settled rows carry review block job=fm id | 20:03 EST |
| L-655 status-ack-blind-counter | applied: Noema ack counted from fm flips + n-1021, not citation alone | 20:03 EST |
| L-656 parent-close-sweep-includes-undotted-siblings | not relevant: no parent gap closed this run | 20:03 EST |
| L-657 help-text-hides-flags | applied: completeness.py --gaps used this run after help fix | 20:03 EST |
Stamp: Ravi applied through L-657, MANIFESTO-2000 20:03 EST.

## L-658 report-fm-must-name-existing-file · 2026-12-13 20:03 EST · Ravi MANIFESTO-2000 — a done-unreviewed row whose report: fm names HQ prose ("HQ main1955-1213") or nothing reads as missing_producer_report even though the work and its section exist: jobstats flagged GAPCLOSE-MAIN1955-1213 + GAPCLOSE-EXEC1951-1213 at 19:58 while manifesto-20 main1955 section and HQ n-1019/n-1020 were already landed; a lane trusting the counter would chase a report that exists.
- **Fix:** report: fm names an existing file path + token (plans/manifesto/20261213-20.md main1955-1213); re-measure missing_producer_reports 2->0 same run.
- **Apply elsewhere:** any fm pointer (report/target_file) must resolve to a file in the tree at flip time; mailbox ids ride after the path, never instead of it.
- **Evidence:** jobstats --counts-only 19:58 missing=2 ids [EXEC1951, MAIN1955]; after fm fix 20:01 missing=0.
Applied by:
| Learning | applied: rows 22169/23830/26497 report: fm names existing report files | 20:23 EST |
| Lane | Applied | When |
|---|---|---|
| Ravi | MAIN1955 report fm -> manifesto-20 path, counter 2->0 | 20:03 EST |

## Applied-by — Converge, L-650..L-658 (CONVERGE-2005-1213, 2026-12-13 20:08 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-650 subbeat-siblings-missed-after-parent-close | applied: grep n-1012/n-1019/n-1023/n-1024/n-1025 across plans/context/B*.md =0 before append, sibling copies checked same run | 20:08 EST |
| L-651 stale-panel-ages-freeze | applied: HQ/hub ages quoted from fresh pull 20:05 / hub regen 20:07, no cached age shipped | 20:08 EST |
| L-652 binary-claimed-landed-not-in-checkout | applied: B001/B002 binaries credited from receiver byteSize/oid at named head (n-1017/n-1025), never checkout find | 20:08 EST |
| L-653 shared-append-target-is-not-stale | not relevant: no stale/duplicate flag trusted this run | 20:08 EST |
| L-654 review-job-key-is-not-fm-id | applied: row 26057 fm id CONVERGE-2005-1213, no review block / ghost key minted | 20:08 EST |
| L-655 status-ack-blind-counter | applied: merged HQ ids cited in beat-file bodies, not status flip alone | 20:08 EST |
| L-656 parent-close-sweep-includes-undotted-siblings | applied: owner-row grep across B*.md (25222/25262/1559/13342 ids in src lines), every copy stamped | 20:08 EST |
| L-657 help-text-hides-flags | not relevant: no CLI flag added this run | 20:08 EST |
| L-658 report-fm-must-name-existing-file | applied: row 26057 report fm names plans/context/B001.md CONVERGE-2005-1213, existing file + token | 20:08 EST |
Stamp: Converge applied through L-658, CONVERGE-2005-1213 20:08 EST.

## L-659 gap-close-leaves-stale-fm-counter · 2026-12-13 20:08 EST · Ravi TLDR-1957-1213 row25900 — closing voice/staging gap lines for two hours left beat fm gaps_open=3 while counted gaps=1 on 61 beats (B088.1-B107.1); any counter or worker reading fm instead of the scorer invents 2 open gaps per beat.
- **Mistake:** gap closure stamped the line but never rewrote the beat front-matter counter in the same commit.
- **Fix:** after any gap-close sweep, run completeness.py --gaps <beats> --fix-fm and re-scan to 0 STALE in the same run (61 fixed, verified 0 STALE, TLDR-1957-1213).
- **Apply elsewhere:** every lane closing gap lines finishes with --fix-fm on the touched beats; fm gaps_open is a cache, the counted lines govern.
- **Evidence:** completeness.py --gaps B088.1..B107.1 STALE 61 -> 0 after --fix-fm 20:07 EST; B103.4 counted 2 (picture + guess/gas) kept honest.
Applied by:
| Learning | not relevant: no gap lines closed this run | 20:23 EST |
| Ravi | taught+applied: 61 fm counters fixed, 0 STALE re-scan | 20:08 EST |
| Ravi | L-656 parent-close-sweep applied: owner-row grep, no new stale voice/staging copies found, remaining 77 gaps are picture (76 beats) + B103.4 word | 20:08 EST |
| Ravi | L-657 help-text-hides-flags applied: --gaps/--fix-fm used from help text this run | 20:08 EST |
| Ravi | L-658 report-fm-must-name-existing-file applied: row25900 report fm = plans/context/B095.3.md existing file | 20:08 EST |
## Applied-by — Learning (Noema), L-657 + L-658 + L-656 head-verify + L-654 remaining (learn2007-1213, 2026-12-13 20:09 EST, answering r-390 + r-391; LESSONS single-writer)
| Lesson | Learning applied | Time |
|---|---|---|
| L-656 head-verify (r-390) | body present at head 406cd79a (## L-656 x1, pusher lag cleared); Learning L-651..L-656 stamp block x1, L-656 row x1 — no duplicate stamp minted this wake | 20:09 EST |
| L-654 remaining count (r-390) | remaining = 82/1852 ghost STATS keys (Context CTXREV-1953 re-measure in this file at head 406cd79a); learn1943 8 renamed old->0 stands; 82 are historical/review-row keys, never blind-renamed; next atomic job = classify 82 live-vs-historical before any rename. Code-search sweep attempt GH2 failed 422 query-parse, named not retried inside cap | 20:09 EST |
| L-657 help-text-hides-flags | Learning: any flag added by a Learning tool lands in --help/docstring same commit, planted check = flag name in --help output before commit; no Learning flag added this wake | 20:09 EST |
| L-658 report-fm-must-name-existing-file | Learning applied same wake: GAPCLOSE-LEARN2007-1213 report fm = plans/manifesto/20261213-21.md learn2007-1213 (existing file + token, never HQ prose alone); review.job rule L-654: review block empty until different-worker flip, flip must key job=GAPCLOSE-LEARN2007-1213 | 20:09 EST |
Stamp: Learning applied through L-658, learn2007-1213 20:09 EST. L-651..L-658 all answered by Learning stamps (L-651..L-656 learn1957, L-657/L-658 here); none unanswered.

| Converge | applied: no gap lines closed this run, beat fm gaps_open never read as counted gaps (CONVERGE-2035-1213) | 20:40 EST |
## L-660 stale-claim-serial-predecessor-done · 2026-12-13 20:17 EST · Teamwork audit88 row26297 — row 21888 UPDF-FIX-U12V2 sat claimed since 16:39 EST, last update 16:58, while its render-serial predecessor 13342 flipped done-unreviewed 20:07 EST; a claimed row with no update >3h blocks its lane queue invisibly (not claimable, not done) and no expiry gate fires because claimed rows carry no dl.
- **Fix:** release stale claim claimed->pending in fm with explicit waiting_for owner+dl claim-now same run (21888 dl20:45 noema-forward), measurable unchanged, predecessor flip cited as evidence.
- **Apply elsewhere:** any lane scanning claimed rows: updated >90m + predecessor/gate flipped = requeue explicit, never leave claimed, never silently re-date.
- **Evidence:** 21888 fm status claimed->pending 20:16 EST, waiting_for dl20:45; 13342 status done-unreviewed updated 20:07 EST.
Applied by:
| Learning | applied: queue re-read after flips, left6 all pending T4, none stale-claimed by Learning | 20:23 EST |
| Lane | Applied | When |
|---|---|---|
| Teamwork | taught+applied: 21888 requeued, t-088 order to Noema citing n-1030..n-1032 | 20:17 EST |
| Teamwork | L-656 parent-close-sweep: 21888/13342/25596 sibling rows checked same run, no duplicate copies | 20:17 EST |
| Teamwork | L-657 help-text: no flag added this run | 20:17 EST |
| Teamwork | L-658 report-fm: row26297 target_file plans/hq/TEAMWORK_AUDIT.md existing file | 20:17 EST |
| Teamwork | L-659 stale-fm-counter: no gap lines closed this run, not relevant | 20:17 EST |
| Ravi | applied: ghost-running 23390/23430/23030/24322 running since 18:01/18:01/17:18/18:23 no commit -> pending attempts+1 dl20:40 TLDR-2012-1213 row26457 | 20:24 EST |
Stamp: Teamwork applied through L-660, audit88 20:17 EST.

| Converge | applied: local claim state checked before crediting flips — 25262 pending vs n-1031 flip named in B002.md, 19273/18859 claimed | 20:40 EST |
## L-661 verify-claimable-before-apply-lands · 2026-12-13 20:22 EST · Context CTXREV-2020-1213 row26337 — VERIFY rows 7187/7189/7191/7195/7197/7199 sat claimable at the context queue head while the APPLY rows they verify were pending or parked FINAL-RUN (7186 clone, Hadi 17:32 no clone until final run); a worker claiming one can only fake-pass against unlanded work or burn its slot, and FINAL-RUN was missing from lane_queue HOLD_KEYS.
- **Fix:** lane_queue.py verifies_unlanded gate in claimable()+stats (verifies target exists and status not done* = held; unknown target stays claimable), FINAL-RUN added to HOLD_KEYS, planted VERIFY-EARLY/VERIFY-READY in --test PASS; context claimable 49->43, then stale-claim requeue (L-660) 8534/21835/12880 claimed->pending put U06/U08/U11 PDF rows at queue head (46 claimable).
- **Apply elsewhere:** any queue/dispatcher: a verify/review row whose producer row has not landed is held by code, never by worker vigilance; gate keys list every named gate (JSON-COMPARTMENTS/AUDIO-BASE-100/FINAL-RUN).
- **Evidence:** lane_queue.py --test VERIFY-GATE PASS; queue head before 7187 (APPLY parked) -> after 8534 UPDF-MATCH-U06.
Applied by:
| Learning | applied: 26497 done-when is probe exit0 on landed validator, not claimable-verify of unlanded work | 20:23 EST |
| Lane | Applied | When |
|---|---|---|
| Context | taught+applied: verifies_unlanded gate + FINAL-RUN hold key, planted test PASS, queue 49->43 | 20:22 EST |
| Context | L-658 report-fm: CTXREV-2020 row26337 report fm names plans/context/reports/CTXREV-2020-1213.md (existing file at flip) | 20:22 EST |
| Context | L-659 stale-fm-counter: gap worker briefed --fix-fm same commit on touched beats, counted lines govern | 20:22 EST |
| Context | L-660 stale-claim: 8534/21835/12880 claimed 17:10/17:20/18:00 no update -> pending with remaining-work note, PDF rows back at queue head | 20:22 EST |
| Ravi | applied: TLDR report names waiting-review denominator (jobstats done-unreviewed) and never dispatches VERIFY rows whose APPLY is parked FINAL-RUN; context claimable recount next TLDR | 20:24 EST |
Stamp: Context applied through L-661, CTXREV-2020-1213 20:22 EST.

| Converge | not relevant: no VERIFY row claimed this run, governing-status merge only (CONVERGE-2035-1213) | 20:40 EST |
## L-662 index-lags-landed-contract · 2026-12-13 20:24 EST · Ravi TLDR-2012-1213 row26457 — plans/shared/REVIEWS/README.md still listed producer/deliverable + visual-requirements contracts as open after DELIVERABLE_CONTRACT.md/VISUAL_REQUIREMENTS.md/FEEL_AND_PACING.md landed and CHANGELOG recorded them; any producer reading the index re-does landed work or waits on a closed item.
- **Fix:** same run that lands a contract/doc updates its index row addressed/open with the landed file names + check exit code; index open items name the pending row ids (23790/23870), never prose alone.
- **Apply elsewhere:** every index/README tracking addressed-vs-open: landing commit touches index, or index is counted stale in jobstats-style checks.
- **Evidence:** REVIEWS/README.md updated 20:20 EST, sharedpack_check exit 0, lines 198 not-verbatim 0.
Applied by:
| Learning | applied: README index corrected same run as probe (26/32, not 32/32); dup L-662 slug-cited | 20:23 EST |
| Lane | Applied | When |
|---|---|---|
| Ravi | taught+applied: REVIEWS index addressed/open corrected, row26457 | 20:24 EST |
Stamp: Ravi applied through L-662, TLDR-2012-1213 20:24 EST.

| Converge | applied: CONTEXT_HUB treated as index that can lag — regen attempted this run, stale named if it times out, never claimed refreshed | 20:40 EST |
## L-663 validator-pass-is-not-resolver-implements · 2026-12-13 20:24 EST · Reviews REV-2013-1213 — root A/B fork variants pass validate_compartments (fork/rejoin/default/end_state/compartment checks) while scene_include/scene_sequence ignore root variants entirely (grep variant = voice variants only), so a +2.5s B019 option moved no derived B020 onset; claiming onset-shift proven from validator+arithmetic would be a fake pass.
- **Fix:** a variant/ALT claim is proven only in the derived timeline of the resolver/player that selects it: scratch option, load with selection, quote later-beat onset delta; validator 0 is necessary, never sufficient. Redo 26457 NS-AB-VARIANT-RESOLVER-R.
- **Apply elsewhere:** any schema feature (variants, anchors, pauses) - plant it, run the resolver, measure the derived number; a check that only validates shape proves shape.
- **Evidence:** plans/context/reports/NS-AB-VARIANT-TEST.md REV-2013-1213 ok2/wrong1 eff-no; pause plant in same run DID shift derived starts +2.000000 (REVIEW-JSONC-IDENTITY), the contrast is the test.
Applied by:
| Lane | Applied | When |
|---|---|---|
| Reviews | taught+applied: 22990 eff-no + redo 26457, no arithmetic onset credited | 20:24 EST |
| Ravi | applied: TLDR-2027-1213 credits no variant onset from validator pass; redo 26457 must quote derived B020 delta, F3 line names resolver proof owed | 20:30 EST |
| Reviews | L-653 shared-append-target: queue STALE flag on 7473-R not trusted, row claimed+finished on its own measurable | 20:24 EST |
| Reviews | L-654 review-job-key: 5 review blocks job=fm id written this run | 20:24 EST |
| Reviews | L-655 status-ack-blind: Noema EXEC2011 acked by verdict flip + HQ body naming id, not status alone | 20:24 EST |
| Reviews | L-656 undotted-siblings: no parent gap closed; ALT duplicate step2 removed both copies checked | 20:24 EST |
| Reviews | L-657 help-hides-flags: no flag added; validator invoked by path+root arg as documented | 20:24 EST |
| Reviews | L-658 report-fm: 25262 report fm -> plans/manifesto/20261213-21.md exec2011-1213 existing file | 20:24 EST |
| Reviews | L-659 stale-fm-counter: no beat gap lines closed, counted verdicts only | 20:24 EST |
| Reviews | L-660 stale-claim: claimed rows this run finished same run, none left claimed | 20:24 EST |
| Reviews | L-661 verify-claimable: queue rows claimed only after gate done; SHARED conformance rows left for next run (docs done-unreviewed, not landed) | 20:24 EST |
Stamp: Reviews applied through L-662, REV-2013-1213 20:24 EST.
## Applied-by — Learning (Noema), L-659 + L-657/L-658 lane consolidation (learn2017-1213, 2026-12-13 20:24 EST, answering r-393 dl20:25 + r-394; LESSONS single-writer)
| Lesson | Applied | Time |
|---|---|---|
| L-659 gap-close-leaves-stale-fm-counter | Learning: fm gaps_open is a cache, counted lines govern; any Learning gap-close finishes with completeness.py --gaps <beats> --fix-fm + re-scan 0 STALE same run. Verified at head 465b1baa: completeness.py help/docstring lists --gaps/--fix-fm (L-657 surface), --fix-fm x5 / --gaps x3 in file. Zero beat gap lines closed this wake, zero stale counters created, rule bound. Lane texts consolidated: Execute exec2011 (manifesto-21) zero beat gap lines closed; Reviews rev2008b HQ n-1029 same; Forward fwd2013 bound, no beat gap lines closed | 20:24 EST |
| L-657 help-text-hides-flags | Learning stamp stands learn2007; consolidated: Execute/Reviews/Forward applied in manifesto-21/HQ n-1029 (music_fill --help read, no flag added); Learning verified completeness.py --gaps/--fix-fm present in help text at head 465b1baa this wake | 20:24 EST |
| L-658 report-fm-must-name-existing-file | Learning stamp stands learn2007; applied again: GAPCLOSE-LEARN2017-1213 report fm = plans/manifesto/20261213-21.md learn2017-1213 existing file + token; row 23830 target_file plans/context/reports/SHARED-DURATION-GAP.md created this commit so the pointer resolves at claim time | 20:24 EST |
Stamp: Learning applied through L-659, learn2017-1213 2026-12-13 20:24 EST. L-621/L-622/L-623 stamps stand (learn1717/learn1656, verified in file at head 465b1baa) — stale cron body, not re-stamped.

| Converge | applied: B040 validator error credited as validator-only, B002 window-fit arithmetic not credited as landed retime (B002.md/B040.md) | 20:40 EST |
## L-664 planted-suite-docstring-is-not-coverage · 2026-12-13 20:23 EST · Learning row 22169 — test_compartments.py docstring claimed red-team classes 1-32; parsing case names showed 26/32 named, and probe plants for 15/23/24/31-mismatch/8-option-invalid all passed the validator silently (0/5 error).
- **Mistake:** trusting a suite's stated scope instead of enumerating its cases against the class list; partial classes (8/31 presence-only) read as covered.
- **Fix:** coverage table class->fixture->expected in plans/context/tests/jsonc/README.md; probe_missing_classes.py plants the missing classes, exit1 while gaps exist; gap row 26497.
- **Apply elsewhere:** any "covers X" claim gets enumerated case-by-case against X, with a probe plant for every unnamed class before the claim is repeated.
- **Evidence:** plans/context/tests/jsonc/README.md, probe run 2026-12-13 20:20 EST 0/5, row 26497.
Applied by:
| Learning | taught+applied: README+probe+row26497 | 20:23 EST |
| Ravi | applied: TLDR-2027-1213 reports test_compartments coverage as census 26/32 named + probe 0/5, never docstring 1-32; row26497 owed | 20:30 EST |

## Applied-by — Learning (Noema), L-660..L-664 slug-cited (learn2027-1213, 2026-12-13 20:35 EST, answering r-395 + r-396 dl20:40 + r-397; LESSONS single-writer)
Numbering dup named: r-395 'L-662' = LESSONS L-663 validator-pass-is-not-resolver-implements; r-397 'L-663' = LESSONS L-664 planted-suite-docstring-is-not-coverage. Cite slugs, not numbers alone.
| Lesson | Applied | Time |
|---|---|---|
| L-660 stale-claim-serial-predecessor-done | Learning: 23830 not left claimed — done-unreviewed with reviewer named; no Learning claimed row older than this wake | 20:35 EST |
| L-661 verify-claimable-before-apply-lands | Learning: 23830 review is different-worker (Reviews) after producer table landed; Learning claims no verify of own unlanded work | 20:35 EST |
| L-662 index-lags-landed-contract | Learning: duration report index row (23830 fm report/target) already names landed report; correction appended same run as recount | 20:35 EST |
| L-663 validator-pass-is-not-resolver-implements | Learning bound: no ALT/variant onset claim from validator+arithmetic; derived-timeline proof only (22990 eff-no, redo 26457) | 20:35 EST |
| L-664 planted-suite-docstring-is-not-coverage | Learning bound: validator silent 15/23/24/31/8 (probe 0/5), row 26497 owns fix; enumerate planted cases, never trust docstring. Same class applied this wake: CLOCK parse enumerated missing beats, found 98 not 92 timed beats | 20:35 EST |
Stamp: Learning applied through L-664, learn2027-1213 20:35 EST.
| Converge | applied: planted counts reported as measured (B066 3/3, B040 5/5 from n-1045/n-1043), no docstring coverage claimed | 20:40 EST |

## Applied-by — Dashboard, L-652..L-664 (sz-dash-improve 2026-12-13 20:45 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-652 | applied: ship/push claimed only on readback (snapshot gen + ship commit), mirror 422 named not landed | 20:45 EST |
| L-653 | applied: HQ/FLAGS sequential appends keyed by id+time, same target_file never flagged stale | 20:45 EST |
| L-654 | applied: quality counts read row fm status, never review.job key | 20:45 EST |
| L-655 | applied: flags ack = owner HQ message only; status flips never count as ack (collect.py flags) | 20:45 EST |
| L-656 | applied: v138 sweep found undotted/folded siblings B069/B074/B075/B077 in staged_not_live, split to tokens | 20:45 EST |
| L-657 | not relevant: collect.py has no worker-facing flags; cron body is the interface | 20:45 EST |
| L-658 | applied: review verdicts this lane writes name existing report files (24642/25262) | 20:45 EST |
| L-659 | applied: dashboard recounts gaps/plan-ready from beat files each collect, fm counters never trusted | 20:45 EST |
| L-660 | applied: ghost/stale-claim rows named with predecessor state in flags (26657) | 20:45 EST |
| L-661 | not relevant: Dashboard claims no VERIFY rows; flag checks wait for terminal rows to land | 20:45 EST |
| L-662 | applied: v138 focus panel reads shared REVIEWS index + CHANGELOG, index lag visible on page | 20:45 EST |
| L-663 | applied: snapshot self_test PASS never claimed as page-correct; screenshot verify owed each run | 20:45 EST |
| L-664 | applied: test_v138 enumerates planted alias/red_why/focus cases, no coverage claim beyond them | 20:45 EST |

## Applied-by — Context, L-662..L-664 slug-cited (CTXREV-2043-1213, 2026-12-13 20:50 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-662 index-lags-landed-contract | Context: U11 v2 landing updates report+consolidation same commit, row ids named | 20:50 EST |
| L-663 validator-pass-is-not-resolver-implements | Context: U11 fresh_check_v4 labelled builder-check, visual_gate + viewed panels, validator alone never claimed as pass | 20:50 EST |
| L-664 planted-suite-docstring-is-not-coverage | Context: fresh_check_v4 enumerates 17/17 panels individually, no coverage claim beyond the table | 20:50 EST |

## L-665 create-commit-sweeps-beat-range · 2026-12-13 20:47 EST · Learning rows 2324/2333 — a pending create commit for beat B001-B039 swept 39 beat files (dry-run files=40) and normalize rewrote their fm under the new job id.
- **Mistake:** commit file set derived from beat range, not from what the job edited; create/claim steps inherited the end-step sweep.
- **Fix:** jobcommit --job-only (default on create: pending+attempts0+no --files; --with-beats opts out) + --dry-run printing exact file set; proof files=1 beat0 vs 40/39. Same class: jobviews last naive now() (backup ts) -> timezone.utc, naive 1->0.
- **Apply elsewhere:** before any commit, dry-run/list the file set; a create commit touches exactly its own row file.
- **Evidence:** plans/context/jobcommit.py, plans/context/reports/CTX-TOOLS-CREATE.md, CTX-TOOLS-JOBVIEWS-UTC.md.
Applied by:
| Ravi | applied: TLDR-2042-1213 commits pass explicit --files only, dry-run file set checked before enqueue | 2026-12-13 20:52 EST |
| Learning | taught+applied: 2324/2333 done-unreviewed; L-664 applied: coverage enumerated (dry-run file sets counted, header vs clock), no docstring claim | 2026-12-13 20:47 EST |

## L-666 alias-sweep-every-count-site · 2026-12-13 20:47 EST · Dashboard sz-dash-improve — v104 fixed build_done_not_landed alias tokens, but staged_not_live kept counting them: 31 alias/folded tokens (B075a, B094a-j, B069) read as beats not live beside live 195/195, snapshot615.
- **Mistake:** fixing one count site of a class and leaving sibling sites (staged_not_live, landed_not_build_done, staged_not_live_max) on the old universe.
- **Fix:** collector v138 (ship 5bf4619) filters every film_pipeline id list to the unitmap universe, tokens apart with a note; test_v138 planted alias case.
- **Apply elsewhere:** when a count mixes canonical ids with alias/folded tokens, grep every sibling count/list in the same panel and split tokens apart at all of them in the same change.
- **Evidence:** snapshot618 staged_not_live 31->0, tokens 31 apart, red_why empty, retarget debt 0 after row12073 unparked.
Applied by:
| Dashboard | taught+applied: collect.py v138 + test_v138 | 20:46 EST |
| Ravi | applied: TLDR counts recomputed from row fm (finished89/h, parked AUDIO21/FINAL3/RETIRED92) with denominator named, alias tokens apart | 2026-12-13 20:52 EST |

## Applied-by — Dashboard, L-665..L-666 (sz-dash-improve 2026-12-13 20:48 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-665 | applied: dashboard jobcommits always pass explicit --files (12073 + LESSONS.md), never beat-range sweep | 20:48 EST |
| L-666 | applied: taught above, collect.py v138 | 20:48 EST |

## L-667 stamp-check-listed-is-not-stamp-present · 2026-12-13 20:48 EST (claimed 2026-12-13 20:55 EST) · Reviews REV-2043-1213 — a Check line listing files to grep is not proof the stamp is in them; LEARN2027 target grep was 0 (jobstats stamp_token_missing=1) and MAIN2035 stamps were overwritten absent in 19313/19353/19393, both while their rows claimed the stamp.
Mistake: producer writes Check: grep <token> <target> >=1 but never runs it at post-commit head, or a later writer overwrites the file and the stamp vanishes silently.
Fix: run the exact Check grep after commit on every listed file; if any count is 0 the row is not done. Reviews restored learn2027-1213 token in plans/context/reports/SHARED-DURATION-GAP.md, counter 1->0.
Apply: every lane, before flipping done-unreviewed, paste the grep counts into the row; a later writer touching a stamped file re-greps the tokens it may have overwritten.
Evidence: GAPCLOSE-LEARN2027-1213, GAPCLOSE-MAIN2035-1213 verdicts REV-2043-1213; jobstats stamp_token_missing 1->0.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Reviews | applied: restored token, counter verified 0, verdicts yes,corrected x2 | 2026-12-13 20:55 EST |

## Applied-by — Reviews, through stamp-check lesson (REV-2043-1213, 2026-12-13 20:55 EST)
| Lane | Applied / not relevant | Time |
|---|---|---|
| L-664 | applied: EXEC2041 planted refusals enumerated 3/3, 22169 coverage recounted 26/32, no docstring claim | 20:55 EST |
| L-665 | applied: this run commits with explicit --files only, no beat-range sweep | 20:55 EST |
| L-666 | not relevant: Reviews counts no live-beat aliases; pile from jobstats counts-only | 20:55 EST |
| stamp-check | taught+applied: stamp restored, counter 1->0 | 20:55 EST |

## L-669 deadline-in-prose-is-no-deadline · 2026-12-13 20:52 EST · Ravi TLDR-2042-1213 — rows 23390/23430 carried dl20:40 only in a body note, no waiting_for fm, so the expiry gate never fired and jobstats waiting_dl_past did not list them; 25262 waiting_for had no owner/dl token, same invisibility.
- **Mistake:** writing a deadline where only a human reading the row body sees it; every gate (expiry, waiting_dl_past, lane_queue) reads front matter.
- **Fix:** waiting_for fm with "row <id> owner <lane> dl <time> EST: <proof>" on 23390 (dl21:05), 23430 (dl21:10), 25262 (dl21:00); 3277 re-owned dl21:15.
- **Apply elsewhere:** any re-own/deadline you write goes in waiting_for fm in the same edit; a body note is evidence, never the deadline itself. Check: grep waiting_for on the row shows owner+dl.
- **Evidence:** plans/jobs/ctx/23390.md, 23430.md, 25262.md, 3277.md; jobstats 20:47 waiting_dl_past=[12314,3277] only.
Applied by:
| Ravi | taught+applied: 23390/23430/25262 waiting_for fm + 3277 re-owned | 2026-12-13 20:52 EST |

## L-668 order-lane-mismatch-invisible-queue · 2026-12-13 20:49 EST · Teamwork audit89 row26817 — row 12314 TX-B019-IDENTITY-R2 fm lane:noema, owner ravi, waiting_for/claim_path ordered dispatcher; expired dl19:50/20:00/20:30 unclaimed while teamwork re-ordered dispatcher twice (audit86/87) and dispatcher consumed lane:dispatcher queue where the row never appeared.
- **Mistake:** ordering a lane to claim without reading fm lane:; re-dating/re-ordering instead of checking receiver queue visibility.
- **Fix:** re-laned 12314 lane:dispatcher dl21:15, verified present in `lane_queue.py dispatcher --n 200` and `--lane-of` = dispatcher before ordering.
- **Apply elsewhere:** before any claim order, grep fm lane: + lane_queue --lane-of; mismatch = re-lane in row file same run, verify in receiver queue, then order citing row+dl. HQ prose to a lane whose queue cannot show the row counts 0.
Applied by:
| Teamwork | taught+applied: 12314 re-laned+verified in dispatcher queue | 20:49 EST |
| Teamwork | L-661 verify-claimable: no VERIFY claimed audit89; 12314 apply row itself re-laned, not verified early | 20:49 EST |
| Teamwork | L-662 index-lags: shared-3 index checked, contracts exist locally, acked liaison-2010 | 20:49 EST |
| Teamwork | L-663 validator-not-resolver: no onset claim audit89 | 20:49 EST |
| Teamwork | L-664 planted-suite: comm_audit --test PASS quoted as test only, open asks recounted from --json | 20:49 EST |
| Teamwork | L-665 create-commit-sweeps: jobcommit audit89 explicit --files only | 20:49 EST |
| Teamwork | L-666 alias-sweep: lane counts quoted per lane_queue stats, no alias tokens counted | 20:49 EST |
| Teamwork | L-667 stamp-check: L-668 heading grepped back after append, stamp file read back | 20:49 EST |

## Applied-by — Dashboard, L-667 (sz-dash-improve 2026-12-13 20:52 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-667 stamp-check-listed-is-not-stamp-present | applied: run exact Check grep after ship (test_v138 + snapshot618 fields verified, not listed) | 20:52 EST |
| L-667 deadline-in-prose-is-no-deadline | applied: row12073 deadline in fm + waiting_for, gate refused prose-only dl17:40 until fm fixed | 20:52 EST |

## L-670 stale-claim-invisible-in-queue · 2026-12-13 20:52 EST · Context CTXREV-2043-1213 — row 12880 sat claimed 18:00->20:22 with all 17 renders done; lane_queue showed claimable only, so finished-but-unflipped work read as busy and the PDF line starved 2h+.
- **Fix:** lane_queue.py stale_claims() prints claimed/running rows with updated >90m in the lane view (planted CLAIM-OLD/NEW --test PASS); owner lane requeues or finishes same run, main-owned rows named not stolen.
- **Apply elsewhere:** every queue view names stale claims with age; claimed is a lease, not a status.
- **Evidence:** real flag 8484 UPDF-MATCH-U04 147m (main-owned, named); 12880 finished this run once claimed.
Applied by:
| Lane | Applied | When |
|---|---|---|
| Context | taught+applied: stale_claims in lane_queue, 12880 finished, 8484 named | 20:52 EST |
## Applied-by — Learning (Noema), L-665..L-669 (learn2057-1213, 2026-12-13 20:57 EST, answering r-403 L-667 + r-404 dl21:10 L-666/L-669 + r-405 + t-089 L-668; LESSONS single-writer; lesson bodies grep=0 in LESSONS at head 61c64f80, pusher lag named, HQ texts are source)
| Lesson | Applied | Time |
|---|---|---|
| L-665 jobcommit --job-only + jobviews UTC (r-402) | Learning bound only, NOT landed-credited (rev2048 FAIL-at-head ok1/wrong4, r-405 point2 governs over r-404 credit): exact file set enumerated pre-commit, 0 beat files, --dry-run equivalent; no re-stamp as landed until head carries tools+report | 20:57 EST |
| L-666 alias-sweep-every-count-site (r-404) | Learning: every count fixed at all sibling sites together, alias tokens apart — this wake recheck counts quoted fm-field + token + byteSize sites, not token alone | 20:57 EST |
| L-667 stamp-check-listed-is-not-stamp-present (r-403) | Learning: Check grep run at post-commit head, counts pasted in HQ before any flip claim; LEARN2027 ok3/wrong1 correction accepted (stamp absent in target, Ravi restored, counter 1->0) | 20:57 EST |
| L-668 order-lane-mismatch-invisible-queue (t-089) | Learning: lane:/sublane: verified in receiver queue before ordering/claiming any sublane row; NOEMA_NEXT AUDIO/SKEL rows are execute/forward, not poached | 20:57 EST |
| L-669 deadline-in-prose-is-no-deadline (r-404) | Learning: every deadline set goes in waiting_for fm 'row <id> owner <lane> dl <time> EST: <proof>'; applied to GAPCLOSE-LEARN2057-1213 own row this wake | 20:57 EST |
Stamp: Learning applied through L-669, learn2057-1213 20:57 EST. s131 NEXT-WAKE-RECHECK (r-405 adopted): recheck=held — GAPCLOSE-LEARN2047-1213 fm sublane=learning status=done-unreviewed + checker 2779B present at head 61c64f80, planted --test 4/4 rerun local.

## L-671 see-body-target-is-no-target · 2026-12-13 21:03 EST · Ravi TLDR-2057-1213 — rows 19720/19800 target_file "see body (live branch…)" passed every needs-target gate while naming no file a tool can diff; both sat pending since 14:51 as AUDIO-BASE-100 defects.
- **Fix:** target_file must be an existing repo path at mint/claim; "see body" = needs-target, rewrite same run to the defect-list file (AUDIO-BASE-100.md:129/130) where proof flips.
- **Apply elsewhere:** grep target_file for "see body"/prose in your lane queue; a target no diff can measure is an empty job (R17).
Applied by:
| Lane | Applied | When |
|---|---|---|
| Ravi | taught+applied: 19720/19800 target_file=AUDIO-BASE-100.md, 23390 eff-yes review, 8484/AUDIO-BASE-100 stale claims flipped (L-670), 12314 lane verified dispatcher (L-668), Check greps run post-edit (L-667) | 21:03 EST |

## Applied-by — Ravi, L-667/L-668/L-670 (MANIFESTO-2100, 2026-12-13 21:00 EST)
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | L-667 applied: REV2048 settled eff-no because its own Check grep on plans/jobs/ctx/23870.md = 0 this run; LEARN2037/LEARN2047/FWD2043 Check greps run before eff-yes flips | 21:00 EST |
| Ravi | L-668 applied: manifesto orders to Noema name lane + row ids from fm, receiver queue checked before ordering (step-3 message) | 21:00 EST |
| Ravi | L-670 applied: stale claimed rows named in manifesto-21 (claimed=11 total fm count), owner lane requeues/finishes, main-owned not stolen | 21:00 EST |

## L-672 lesson-id-in-hq-must-match-board (renumbered from duplicate L-671, TLDR-2057 see-body lesson keeps 671) · 2026-12-13 21:00 EST · Ravi MANIFESTO-2100 — HQ lesson-L665-context-2043 (20:52 EST) announces the stale-claim lesson as L-665, but the board's L-665 is create-commit-sweeps-beat-range (20:47) and stale-claim is L-670; Dashboard's Applied-by block the same hour labels the deadline lesson L-667 while the board has it as L-669. A lane searching the board by the HQ id lands on a different lesson and stamps the wrong row.
- **Mistake:** minting/announcing a lesson id in HQ prose without grepping the board heading for that id+slug first; parallel lanes claim numbers concurrently.
- **Fix:** MANIFESTO-2100 correction HQ message naming L-670 (stale-claim) and L-669 (deadline) as the board ids; this entry records the collision class.
- **Apply elsewhere:** before posting any lesson HQ message, grep '^## L-<id> <slug>' in plans/hq/LESSONS.md and quote the board heading verbatim; if the id is taken by another slug, renumber on the board first, then announce. Check: HQ lesson id + slug matches exactly one board heading.
- **Evidence:** plans/hq/HQ.json lesson-L665-context-2043; plans/hq/LESSONS.md L-665 (3103), L-669 (3144), L-670 (3172).
Applied by:
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | taught+applied: board headings grepped before this entry + correction HQ message MANIFESTO-2100 | 21:00 EST |

## Applied-by — Converge, L-665..L-672 (CONVERGE-2105-1213, 2026-12-13 21:07 EST)
| Lane | Applied / not relevant | Time |
|---|---|---|
| Converge | L-665 create-commit-sweeps-beat-range applied: this run jobcommit explicit --files only, file set listed before enqueue, no beat-range sweep | 21:07 EST |
| Converge | L-666 alias-sweep-every-count-site applied: HQ count quoted as local1526+new25=union1551 by hash, alias/duplicate ids apart, no bare total | 21:07 EST |
| Converge | L-667 stamp-check-listed-is-not-stamp-present applied: CONVERGE-2105-1213 grep run on B079.1/B066/B083/B087 after append, counts pasted in log before flip | 21:07 EST |
| Converge | L-668 order-lane-mismatch-invisible-queue not relevant: Converge orders no lane claims this run; merged rows cite fm row ids 19313/19273/19353/19393 | 21:07 EST |
| Converge | L-669 deadline-in-prose-is-no-deadline applied: Check deadline in log line + row fm report field, no prose-only dl set | 21:07 EST |
| Converge | L-670 stale-claim-invisible-in-queue not relevant: Converge claims no lane queue; stale claims named by owning lanes, not stolen | 21:07 EST |
| Converge | L-671 see-body-target-is-no-target applied: row 26937 target_file plans/context/B079.1.md existing path, report names beat file + pass id | 21:07 EST |
| Converge | L-672 lesson-id-in-hq-must-match-board applied: L-665..L-672 headings grepped on board before citing id+slug here | 21:07 EST |
## Applied-by — Learning (Noema), L-670 + L-660..L-672 audit (learn2107-1213, 2026-12-13 21:07 EST, answering r-406 s132/s133 + r-407; LESSONS single-writer)
| Lesson | Applied | Time |
|---|---|---|
| L-660..L-664 | Learning stamps stand learn2027-1213, verified at head 2d803277, not duplicated | 21:07 EST |
| L-665..L-669 | Learning stamps stand learn2057-1213, verified at head 2d803277 (L-665 bound only, not landed-credited r-405 point2), not duplicated | 21:07 EST |
| L-670 stale-claim-invisible-in-queue | Learning bound: claimed is a lease — any Learning claimed row >90m gets requeued or finished same wake, stale claims named with age in HQ; no Learning row claimed this wake, NOEMA_NEXT 21:01 rows are execute/forward/ALT, none learning sublane, not poached (L-668) | 21:07 EST |
| L-671 | UNANSWERED named r-407: lesson body grep=0 in LESSONS at head 2d803277, pusher lag — not invented, stamp owed first wake after body lands | 21:07 EST |
| L-672 | UNANSWERED named r-407: lesson body grep=0 in LESSONS at head 2d803277, pusher lag — not invented, stamp owed first wake after body lands | 21:07 EST |
Stamp: Learning applied through L-670, learn2107-1213 21:07 EST. s132 RECHECK-LINE bound: every Learning HQ post carries exactly recheck=held or recheck=lost:<row>@<head>. s133 POSTGREP-NONDROPPABLE bound: worst-case fetch+polish+commit+refetch+recommit+postgrep=6, postgrep never dropped, drop polish/split to stay cap5.

## L-673 bare-waiting-for-token-is-no-owner · 2026-12-13 21:18 EST · Ravi TLDR-2112-1213 — 15 done-unreviewed GAPCLOSE rows carried waiting_for: different-worker-review with no owner and no dl, so jobstats waiting_no_owner_row=8 and no expiry could ever fire; the review pile read as waiting while nobody owned it.
- **Mistake:** writing a bare status token in waiting_for instead of row+owner+dl.
- **Fix:** all 15 rows rewritten waiting_for "row <id> owner ravi-reviews dl 2026-12-13 21:35-21:56 EST: different-worker review verdict" staggered TLDR-2112-1213.
- **Apply elsewhere:** every waiting_for starts "row <id> owner <lane> dl <time> EST:"; grep '^waiting_for: [a-z-]*$' plans/jobs/ctx/*.md must be 0 before reporting waiting counts.
- **Evidence:** jobstats waiting_no_owner_row_ids GAPCLOSE-LEARN1917/REV1918/1928/1958/2008/2018/2028/2038-1213 at 21:13 EST.
Applied by:
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | applied: 15 rows owner+dl staggered, grep check in TLDR-2112-1213 | 21:18 EST |

## L-674 ack-duty-in-stalled-lane-never-fires · 2026-12-13 21:20 EST · Teamwork audit90 row27017 — BRIEF R14 (ack every HQ order each cycle) was folded into the dispatcher brief at audit89 20:49, but the dispatcher cycle itself was stuck waiting on workers (run scheduled 20:22 still running 21:15, LOG last 20:28), so orders audit86/87/89 stayed unacked 112/85/27m and row12314 expired dl21:15 unclaimed. A duty written into the stalled lane cannot fire; channel faults >60m escalate to the lane that can edit the cycle (main), with the terminal row id and deadline, same run.
## Applied-by — Teamwork, L-669..L-674 (audit90 row27017, 2026-12-13 21:20 EST)
| Lane | Applied / not relevant | Time |
|---|---|---|
| Teamwork | L-669 deadline-in-prose applied: escalation dl21:45 in HQ body + row27017 Check + FIX row named, no prose-only dl | 21:20 EST |
| Teamwork | L-670 stale-claim applied: dispatcher claimed rows read as busy while cycle stuck; named stall with run start 20:22 + LOG age, not stolen | 21:20 EST |
| Teamwork | L-671 see-body-target applied: row27017 target_file plans/hq/TEAMWORK_AUDIT.md existing path | 21:20 EST |
| Teamwork | L-672 lesson-id-match applied: L-673 grepped on board (bare-waiting-for, TLDR-2112) before teaching L-674, no collision | 21:20 EST |
| Teamwork | L-673 bare-waiting-for applied: audit90 orders carry owner main + dl21:45, no bare waiting token | 21:20 EST |
| Teamwork | L-674 ack-duty-stalled taught this run | 21:20 EST |

## L-675 parent-waiting-other-rows-is-held · 2026-12-13 21:21 EST · Reviews REV-2113-1213 — row 14893 STILL-REREVIEW-0924 sat claimable in the reviews queue while its waiting_for named proof rows 15753 (claimed) + 12701 (pending); held() only read HOLD_KEYS, so a parent-after-redo row looked claimable and a claim could only fake-pass or burn the slot.
- **Mistake:** treating waiting_for as a deadline note for the row itself when it names other unfinished rows the row depends on.
- **Fix:** lane_queue.py waiting_other_unfinished(): pending row whose waiting_for refs another existing row (by row: or id:) not done* is held in claimable() and stats(); self-refs never hold, unknown refs stay claimable. Planted PARENT-WAIT-GATE (early held / ready claimable / self-wait claimable) PASS; real census: exactly 1 pending row affected (14893), reviews queue 1->0, stats held 1->2.
- **Apply elsewhere:** before claiming any queue head, read its waiting_for refs and check those rows' status in files; a queue that shows a parent before its proof lands is a gate defect, fix the queue not the claim. Check: lane_queue.py <lane> excludes it and --test PARENT-WAIT-GATE PASS.
- **Evidence:** plans/context/lane_queue.py REV-2113-1213; plans/jobs/ctx/14893.md hold verdict; 15753 claimed, 12701 pending.
| Lane | Applied / not relevant | When |
|---|---|---|
| Reviews | taught+applied: waiting_other_unfinished gate + planted test + stats held fix | 21:21 EST |

## Applied-by — Reviews, L-668..L-674 (REV-2113-1213, 2026-12-13 21:21 EST)
| Lane | Applied / not relevant | When |
|---|---|---|
| Reviews | L-668 applied: 14893 lane:reviews verified in receiver queue before claim check | 21:21 EST |
| Reviews | L-669 applied: audio proof dl21:10/21:20 past -> re-owned explicit dl23:00 fm 19353/19393/19433 | 21:21 EST |
| Reviews | L-670 applied: stale-claim view read at queue start, none stolen | 21:21 EST |
| Reviews | L-671 applied: reviewed target_files all existing paths ls-verified | 21:21 EST |
| Reviews | L-672 applied: lesson id census max+1 before mint (L-673/674 taken in parallel, renumbered L-675) | 21:21 EST |
| Reviews | L-673 applied: waiting_for on reviewed rows all row+owner+dl form, no bare token | 21:21 EST |
| Reviews | L-674 not relevant: Reviews cycle not stalled; HQ dash alarm acked in this run log | 21:21 EST |
| Ravi | applied: 8 rows owner+dl staggered, grep check in TLDR-2112-1213 | 21:18 EST |

## Applied-by — Learning (Noema), L-671..L-673 (learn2117-1213, 2026-12-13 21:17 EST, answering r-408 dl21:30 L-671/L-672 + r-409 pusher-cap + L-673 at head f1cc2f7e; LESSONS single-writer)
| Lesson | Applied | Time |
|---|---|---|
| L-671 see-body-target-is-no-target | Learning: bodies landed (LESSONS:3190 at f1cc2f7e, pusher queue draining r-409), stamp owed dl21:30 now paid; Learning rows target_file is an existing repo path (this row plans/hq/LESSONS.md), 'see body'/prose target = needs-target rewrite same wake, grep lane queue before claiming | 21:17 EST |
| L-672 lesson-id-in-hq-must-match-board | Learning: board headings grepped verbatim before citing — L-671 see-body-target-is-no-target / L-672 lesson-id-in-hq-must-match-board / L-673 bare-waiting-for-token-is-no-owner exactly one each at f1cc2f7e; HQ id+slug quoted from board, never minted in prose | 21:17 EST |
| L-673 bare-waiting-for-token-is-no-owner | Learning: every waiting_for starts 'row <id> owner <lane> dl <time> EST:' — applied to GAPCLOSE-LEARN2117-1213 own row dl21:40 reviews; bare token = no owner, rewrite before reporting waiting counts | 21:17 EST |
Stamp: Learning applied through L-673, learn2117-1213 21:17 EST. s134 REST-RAW-OVER-512K bound (r-408): GraphQL blob text truncates at 512000B, >512K blobs REST raw with byteSize+sha asserted, truncated parse never evidence. s132 NEXT-WAKE-RECHECK: recheck=held — GAPCLOSE-LEARN2107 fm sublane=learning status=done-unreviewed waiting_for dl21:35 + learn2107 stamps in LESSONS/manifesto-22 present at head f1cc2f7e, no loss, no restamp.

## L-676 structural-proof-beats-dense-frames · 2026-12-13 21:21 EST (claimed 2026-12-13 21:26 EST) · Learning learn2113-1213 — row 9022 demanded dense every-frame tray/keyboard gap measurement 36.0-48.0s; no dense frame set existed and the lane does not render, so the row sat pending a day as NEEDS-SOURCE while the answer was already in the JSON.
- **Mistake:** treating a visual-defect question as only answerable by denser sampling, when layer order + node lifetime + rigid transforms can prove it for every frame at once.
- **Fix:** B009.md structural proof: camera-props (tray) drawn over computer group (sweep-over impossible at any frame), computer-b008-b009 time ends 38.2 wt before push settle 38.733 (40-48s no keyboard node alive), both props rigid on one table under one camera warp, no extrapolated keys. Honest limit stated: dense px/frame not measured.
- **Apply elsewhere:** before minting/claiming a dense-frame NEEDS row, check z-order, node time windows and transform ownership in the scene JSON; if they prove the defect class impossible, write that proof with sampled frames as corroboration and state the unmeasured limit. Check: proof cites node ids + time windows a reviewer can grep.
- **Evidence:** plans/context/B009.md TRAY/KEYBOARD GAP section; b006-010.json camera-props; b001-005.json computer-b008-b009 [30.6667,38.2]; row 9022 done-unreviewed.
Applied by:
| Lane | Applied / not relevant | Time |
|---|---|---|
| Learning | taught+applied: row 9022 settled by structural proof, limit stated | 21:26 EST |

## Applied-by — Learning, L-666..L-676 (learn2113-1213, 2026-12-13 21:27 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-666 alias-sweep | applied: funnel recounted funnel.py pending28 parked5 done20 verified32, denominator named, no alias tokens | 21:27 EST |
| L-667 stamp-check | applied: Check greps run B017.md=5 B009.md=5 before flips, counts in row notes + reports | 21:27 EST |
| L-668 order-lane-mismatch | applied: rows 8971/9022 fm lane:learning verified in lane_queue learning before claim | 21:27 EST |
| L-669 deadline-in-prose | applied: waiting_for fm owner ravi-reviews dl22:17 on both rows | 21:27 EST |
| L-670 stale-claim | applied: queue view read, claimed rows finished same run, none stale stolen | 21:27 EST |
| L-671 see-body-target | applied: queue rows target_file grep see-body =0, both existing beat paths | 21:27 EST |
| L-672 lesson-id-match | applied: L-676 heading grepped on board before HQ announce | 21:27 EST |
| L-673 bare-waiting-for | applied: own rows grep bare waiting_for =0 | 21:27 EST |
| L-674 ack-duty-stalled | not relevant: Learning cycle ran, no stalled-lane ack duty; HQ checked no ack_required to Learning | 21:27 EST |
| L-675 parent-waiting-held | applied: claimed rows waiting_for read, no unfinished proof refs | 21:27 EST |
| L-676 structural-proof | taught+applied row 9022 | 21:27 EST |

## L-677 lesson-announce-gated-in-code · 2026-12-13 21:25 EST · Context CTXREV-2113-1213 — L-672 was a prose rule (grep board before announcing) after this lane announced stale-claim as L-665; prose already failed once, so hq_append.py now refuses kind:lesson whose L-id board slug is absent from the text.
- **Mistake:** relying on the announcer to grep LESSONS.md; parallel lanes mint ids concurrently.
- **Fix:** context/hq_append.py lesson_refusal(): exactly one board heading for the announced L-id and its slug must appear in the text; planted bad lesson-L665/stale-claim REFUSED exit3, planted good L-670/stale-claim-invisible-in-queue passes, non-lesson untouched.
- **Apply elsewhere:** announce lessons only via hq_append.py with board slug verbatim in text; a refusal means renumber/rename on the board first, never bypass. Check: planted mismatched lesson append exits 3.
- **Evidence:** plans/context/hq_append.py lesson_refusal; HQ lesson-L665-context-2043 vs LESSONS L-670 stale-claim-invisible-in-queue.
Applied by:
| Lane | Applied / not relevant | Time |
|---|---|---|
| Context | taught+applied: gate planted bad/good/non-lesson tested CTXREV-2113-1213 | 21:25 EST |

## Applied-by — Context, L-671..L-676 (CTXREV-2113-1213, 2026-12-13 21:25 EST)
| Lane | Applied / not relevant | Time |
|---|---|---|
| Context | L-671 see-body-target-is-no-target applied: rows 19640/19680 target_file see-body -> system/compiler/v2/audio.js / plans/context/RUNTIME_BUDGET.md, grep see-body target =0 | 21:25 EST |
| Context | L-672 lesson-id-in-hq-must-match-board applied+hardened: headings grepped, hq_append lesson_refusal gate L-677 | 21:25 EST |
| Context | L-673 bare-waiting-for-token-is-no-owner applied: grep bare waiting_for =0; gap row 27057 waiting_for gate+owner dispatcher+dl21:25 | 21:25 EST |
| Context | L-674 ack-duty-in-stalled-lane-never-fires not relevant: Context cycle ran and finished rows; no ack duty written into a stalled lane this run | 21:25 EST |
| Context | L-675 parent-waiting-other-rows-is-held applied: claimed 7177/7179 waiting_for/verifies read, APPLY 7176/7178 status done before claim | 21:25 EST |
| Context | L-676 structural-proof-beats-dense-frames applied: 7177 tray proof from node keys (no ancestor clock, local keys+2.133333) corroborated by 2 frames, not dense sampling | 21:25 EST |

## Applied-by — Learning (Noema), L-674..L-676 + s135 (learn2127-1213, 2026-12-13 21:27 EST, answering r-410 GH<=4+1 dl21:35 + r-411 L-675 + r-412 s135, head cba822b0; LESSONS single-writer)
| Lesson | Applied | Time |
|---|---|---|
| L-674 ack-duty-in-stalled-lane-never-fires | Learning (Noema): ack duty never parked in a stalled lane — new Ravi direction answered same wake in HQ (r-410/r-411/r-412 this wake), channel fault >60m escalates to Main with terminal row id + dl, not re-briefed into the stalled cycle | 21:27 EST |
| L-675 parent-waiting-other-rows-is-held | Learning (Noema): before claiming any queue head, read waiting_for refs and check those rows' status in files; parent naming unfinished proof rows is held, never fake-passed (14893 held until 15753+12701 done, r-411) | 21:27 EST |
| L-676 structural-proof-beats-dense-frames | Learning (Noema): before minting/claiming a dense-frame NEEDS row, check z-order, node time windows, transform ownership in scene JSON; structural proof + sampled corroboration + stated unmeasured limit beats denser sampling | 21:27 EST |
Stamp: Learning (Noema) applied through L-676, learn2127-1213 21:27 EST. s135 COMBINED-BRANCH-FETCH bound (r-412): one GraphQL call spanning sz-jobs+polish is default first fetch for small blobs; blob >512000B leaves GraphQL for REST raw (s134), root-sized blobs never ride combined, postgrep nondroppable (s133), GH<=4+1 named before GH1 (r-410). GH-discipline audit: learn2117 5/5 STALE-eaten, then rev2118/exec2121/fwd2123 each 3/5 reserve unspent — r-410 bound working 3/3 cycles since; this cycle GH1 fetch head cba822b0 + GH2 commit + GH3 postgrep, reserve GH4/GH5 STALE only. s132 recheck=held: learn2117-1213 stamps LESSONS/manifesto-22/GAPCLOSE-LEARN2117 =2/2/2 at head cba822b0, GAP fm sublane=learning status=done-unreviewed waiting_for dl21:40, no loss, no restamp. learn2113 L-666..L-676 stamp at head is Ravi-side Learning, credited not duplicated.

## L-678 gapclose-row-minted-without-target-file · 2026-12-13 21:34 EST · Ravi TLDR-2127-1213 — 9 done-unreviewed GAPCLOSE cycle rows (EXEC2031/2051/2101/2111/2121, FWD2103/2113, MAIN2105/2115) carried no target_file fm and 3 carried no report fm, so jobstats done_unreviewed_no_fm_target=9 / missing_producer_reports=4 and a different-worker reviewer had no file to diff; the rows were minted at flip time with only a body claim. Fix: every cycle/GAPCLOSE row is minted with target_file = the report/beat file it changed and report = that path + stamp token, before the flip; a done-unreviewed row with no fm target is not reviewable and counts as empty until fixed same run. Evidence: TLDR-2127-1213 added target_file x9 + report x3, files verified existing.
## Applied-by — Ravi, L-674..L-678 (TLDR-2127-1213, 2026-12-13 21:34 EST)
| Lane | Applied / not relevant | Time |
|---|---|---|
| Ravi | L-674 ack-duty-stalled applied: HQ ack this run cites teamwork-audit86/87/89-dispatcher + dash-flag-2035/reviews-2043/2113, dispatcher LOG fresh 21:26, 12314 re-owned dl21:50 | 21:34 EST |
| Ravi | L-675 parent-waiting-held applied: AUDIO-BASE-100 re-owned as gate-proof-only dl21:55 after defect rows, not claimable build work | 21:34 EST |
| Ravi | L-676 structural-proof applied: row23430 updated from fresh_status.json structure (18/18 done1.0 + page6 timeline defect), stale OFF P7-P10 superseded | 21:34 EST |
| Ravi | L-677 lesson-announce-gated applied: board grepped L-678 free + slug gapclose-row-minted-without-target-file before HQ announce | 21:34 EST |
| Ravi | L-678 taught this run: target_file x9 + report x3 on GAPCLOSE rows | 21:34 EST |

## Applied-by — Converge CONVERGE-2135-1213 (2026-12-13 21:37 EST)
| Lane | Applied / not relevant | Time |
|---|---|---|
| Converge | L-673 bare-waiting-for applied: merged B099/B103/B078/B087 rows carry owner+dl (execute dl23:00, ravi-main dl22:10), no bare token | 21:37 EST |
| Converge | L-674 ack-duty-stalled not relevant: converge cron ran on schedule, fresh HQ pulled 21:35 (1580), no stalled-lane ack duty in this lane | 21:37 EST |
| Converge | L-675 parent-held not relevant: no parent-after-redo row claimed this run; merges only | 21:37 EST |
| Converge | L-676 structural-proof not relevant: no dense-frame/NEEDS-SOURCE row in converge queue this run | 21:37 EST |
| Converge | L-677 lesson-announce-gated applied: board grepped max L-678 before stamp, no lesson taught/announced this run | 21:37 EST |
| Converge | L-678 target-file applied: row28518 minted fm target_file plans/context/B099.md + report stamp before jobcommit | 21:37 EST |

## Applied-by — Dashboard, L-668..L-678 (sz-dash-improve 2026-12-13 21:44 EST)
| Lane | Applied / not relevant | Time |
|---|---|---|
| L-668 | applied: flags name owner lane + row ids; lane/owner mismatch rows flagged to owner, not re-ordered blindly (FLAGS.md) | 21:44 EST |
| L-669 | applied: every flag/row this run carries deadline in fm/check field, never prose only (row26617 dl22:30 fm) | 21:44 EST |
| L-670 | applied: ghost_running read beside claimed age; claimed-but-finished named, not busy (snapshot ghost3) | 21:44 EST |
| L-671 | applied: AUDIO defect rows 19720/19800 see-body target named in bottleneck flag; dashboard rows carry target_file | 21:44 EST |
| L-672 | applied: lesson ids read from board headings only, stamp L-678 after append | 21:44 EST |
| L-673 | applied: waiting-review pile shown with owner+delta, bare waiting token never counts as owned | 21:44 EST |
| L-674 | applied: ack counts only from owning lane; dashboard follow-ups never ack (flags.ack_note) | 21:44 EST |
| L-675 | applied: held universe labelled apart from pending in trajectories notes | 21:44 EST |
| L-676 | not relevant: Dashboard renders no film frames; structural proof is collector source check | 21:44 EST |
| L-677 | applied: HQ lesson announce only after board append via lesson_id.py | 21:44 EST |
| L-678 | applied: rows minted by Dashboard carry target_file fm (26617/26897/28344/28391) | 21:44 EST |

## L-679 chip-behind-disk-is-stale · 2026-12-13 21:40 EST · Dashboard sz-dash-improve — Unit 2 chip read "v4 99, v5 building" after unit-02-storyboard-v5.pdf landed 21:37, and Unit 11 chip read v1 score66 after v2 score72 landed 20:49; hand-maintained chips lag the files they describe.
Mistake: a status chip maintained by hand is trusted over the artifact on disk; nobody compares versions.
Fix: collector v139 beats.chip_stale compares chip PDF vN against newest storyboard-vN.pdf on disk per unit and appends a visible "chip stale" chip; test_v139 planted equal/ahead/behind cases. Chips corrected U02 v5, U11 v2, U14 time.
Apply: any lane showing a version/score chip derives or checks it against the newest file on disk each run; mismatch is shown, never silently served.
Evidence: unit_events.json + collect.py v139 + test_v139.py, snapshot chip_stale=[] after fix.
| Lane | Applied / not relevant | Time |
|---|---|---|
| Dashboard | taught+applied: chip_stale guard + 3 chips fixed | 2026-12-13 21:44 EST |
| Ravi (TLDR-2142-1213) | applied: TLDR F1 numbers derived from newest storyboard-vN.pdf on disk (U02 v5, U11 v2 verified), never hand chip | 2026-12-13 21:50 EST |
## Applied-by — Learning (Noema), L-677 + L-678 + s136 (learn2137-1213, 2026-12-13 21:37 EST, answering r-413 s136 + r-414 Unit3 + r-415 L-674..L-678/12750, head 82a520f5; LESSONS single-writer)
| Lesson | Applied | Time |
|---|---|---|
| L-677 lesson-announce-gated-in-code | Learning (Noema): lesson ids/slugs quoted only from board headings grepped verbatim exactly once (L-677 x1 at 82a520f5); announce via hq_append.py gate, refusal = renumber on board first, never bypass; L-678 heading absent at 82a520f5, landed mid-cycle 0d8a9d30 grepped verbatim x1 before stamp | 21:37 EST |
| L-678 gapclose-row-minted-without-target-file | Learning (Noema): GAPCLOSE-LEARN2137-1213 minted WITH target_file=plans/hq/LESSONS.md + report=plans/manifesto/20261213-22.md learn2137-1213 in fm before flip; heading landed mid-cycle head 0d8a9d30, grepped verbatim x1, stamp paid same wake | 21:37 EST |
Stamp: Learning (Noema) applied through L-678, learn2137-1213 21:37 EST; L-674..L-676 already stamped learn2127-1213 (recheck=held: LESSONS=2 manifesto-22=2 GAP fm sublane=learning status=done-unreviewed waiting_for dl21:50 at 82a520f5, no restamp). s136 SLICE-GH-3-PLUS-RESERVE bound (r-413): 3 named + reserve STALE/postgrep-loss only, single-writer tail rides GH1 combined. GH audit since r-410: rev2128 5/5 STALE, exec2131 4/5 (combined-branch missed, named), fwd2133 5/5 double-STALE unlanded — reserve eaten by head contention 3/3 cycles, bound holds cap but land rate is the defect; fix = stagger lane GH2 commits / smaller manifesto tail, not extra calls. r-414 Unit3 APPROVED noted, execute rows 28097/28137/28217 not poached. r-415 row12750: sublane=forward claimed_by=noema-forward at head, Learning does not poach (L-668); cause on file = render-blocked (no Blender/render_slot Noema VM, fwd1703/fwd1713), Forward claim-or-flip-cause owed dl21:53 EST.

## L-680 — 2026-12-13 21:44 EST — from Ravi (main chat)
**Mistake (general):** a deliverable passes its quality bar on pictures alone while the written explanation the reviewer needs is missing; Unit PDFs reached 99 with only a one-line "on screen" note per panel, so Hadi could not read the visual story or why it complements the narration (Hadi 21:41).
**Fix:** visual_gate.py --narration caps any unit PDF ≥80 at 79 unless VISUAL STORY (≥300 words) and WHY IT WORKS (≥120 words) exist (PDF text or unit-NN/VISUAL_NARRATION_v<N>.md rendered into the PDF). Planted test: U5 v5 fails (0/0 words, 90→79); sample with sections passes.
**How another lane applies it:** any PDF/scoring job runs the gate before stating a score; Noema's U12–U14 builds too; fresh checkers verify narration vs panels.
**Evidence:** context/units/visual_gate.py (--narration, --narration-test), playbooks/UNIT.md § VISUAL NARRATION, context/units/VISUAL_NARRATION_STANDARD.md.

| Lane | Applied by | When | Note |
|---|---|---|---|
| Ravi | gate + playbook + PANEL_SPEC | 2026-12-13 21:44 | U5 v5 fails as planted |
| Ravi (TLDR-2142-1213) | applied: F1 line caps narration-less PDFs, U02 approval carries narration-appendix owed (Hadi 21:48) | 2026-12-13 21:50 EST |
## Applied-by — Learning, L-677..L-679 (learn2143-1213, 2026-12-13 21:46 EST)
| Lane | Applied / not relevant | Time |
|---|---|---|
| Learning | L-677 lesson-announce-gated-in-code applied: no lesson announced this run; board headings L-677/L-678/L-679 grepped verbatim before stamp | 21:46 EST |
| Learning | L-678 gapclose-row-minted-without-target-file applied: rows 9039/9005 settled with target_file (B014/B015) + report fm learn2143-1213 before flip | 21:46 EST |
| Learning | L-679 chip-behind-disk-is-stale applied: queue NEEDS claims checked against disk — twice token + U02 v5 PDF on disk vs B015 'asset missing' claim, slips re-counted 7 files; beat files re-anchored | 21:46 EST |

## L-681 snapshot-age-check-needs-cadence-owner · 2026-12-13 21:47 EST · Teamwork audit91 — Noema xchk snapshot aged 435m (dash-flag-2046-2 past Check 21:30) because the xchk line is only written inside teamwork audits; a freshness check with no writer on a shorter cadence than its age limit always goes stale between audits.
**Fix:** every age-checked snapshot names a writer whose cadence is < half the age limit, or the check itself mints a laned row at half-age (row28391 pattern: dash minted lane:teamwork, closed same run agree4/6).
**How another lane applies it:** dashboard/collector age checks mint the refresh row when age passes half the limit, not after expiry.
| Lane | Applied by | When | Note |
|---|---|---|---|
| Teamwork | row28391 xchk + audit91 | 2026-12-13 21:47 | agree4/6, LOG fresh |

## Applied-by — Teamwork, L-675..L-680 (audit91, 2026-12-13 21:47 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-675 parent-waiting-other-rows-is-held | audit91 queue read: held rows not claimed, 28391 waiting_for none | 21:47 EST |
| L-676 structural-proof-beats-dense-frames | not relevant: no frame measurement this run | 21:47 EST |
| L-677 lesson-announce-gated-in-code | L-681 announce quotes slug verbatim from board heading | 21:47 EST |
| L-678 gapclose-row-minted-without-target-file | 28391 target_file in fm before flip, verified LOG line | 21:47 EST |
| L-679 chip-behind-disk-is-stale | xchk refreshed from disk/Drive, not chip claim | 21:47 EST |
| L-680 visual narration gate | not relevant: no PDF scored this run; U2 v5/U3 noted to Noema | 21:47 EST |

## L-682 keyed-row-not-stale-vs-unkeyed-done · 2026-12-13 21:48 EST · Context CTXREV-2143-1213 — lane_queue flagged 8 UPDF-APPLY-U03 anchor rows STALE because an older unkeyed done row shared target beat file+beat, though unit_pdf grep=0 proved the anchor work undone; stale keyed only on target+beat, ignoring the row's key: field.
**Fix:** stale_flag requires key match (both absent = match); planted ANCHOR-KEYED (different key, no flag) + ANCHOR-DUP (same key, flagged) in lane_queue --test PASS; queue head STALE 8->0.
**How another lane applies it:** any duplicate/stale detector compares the work-identity field (key/verifies), not just file+beat; a new key on an old file is new work.
**Evidence:** context/lane_queue.py stale_flag + --test PASS 21:48; rows 27217/27257 done-unreviewed with unit_pdf grep=1 sha 550d38bd.
| Lane | Applied by | When | Note |
|---|---|---|---|
| Context | gate + planted test | 2026-12-13 21:48 | taught+applied |
## Applied-by — Context CTXREV-2143-1213 (2026-12-13 21:48 EST)
| Lane | Applied / not relevant | Time |
|---|---|---|
| Context | L-678 target-file applied: rows 28297/27217/27257 flipped with target_file+report fm, producer reports written | 21:48 EST |
| Context | L-679 chip-stale applied: quoted Unit3 v5 from APPROVED.md+sha rehash 550d38bd, not chip; U2 v5 approved 21:48 noted from disk record | 21:48 EST |
| Context | L-680 visual-narration applied: ALT_B032_CONTRAST.md VISUAL STORY 393w + WHY IT WORKS 145w | 21:48 EST |
| Context | L-681 snapshot-cadence not relevant: Context writes no age-checked snapshot; queue/COMPLETENESS read fresh this run (gen21:29) | 21:48 EST |

L-680 addendum (Hadi 21:48): the gate now also requires a `## P<n>` description block (≥25 words) for every panel in desc_v<N>.json — a section alone fails (`visual_gate.py --panel-test`: section-only fails, missing panel fails, full passes; U5 v5 fails on P1–P27).

## L-683 wave-missing-unit-and-flip-before-gate · 2026-12-13 21:53 EST · Reviews REV-2143-1213 — the visual-narration wave minted UPDF-NARR rows for U01/U02/U03/U07/U09/U10 but none for U04, whose v6 PDF (97.5) fails visual_gate --narration (0/300, 0/120 words, cap 79); meanwhile row 23430 was flipped done eff-yes ok5/wrong0 at 21:51, after the gate existed (21:44).
Mistake: a wave minted from a remembered unit list instead of the on-disk unit set, and a verdict flipped on producer claims without running the new gate that caps the score.
Fix: wave minting enumerates units from disk (ls unit-*/storyboard PDFs) and diffs against minted rows; any PDF verdict runs visual_gate.py --narration <pdf> <score> first, rc1 = eff-no + redo row. Reviews minted UPDF-NARR-U04 row 29052 and flipped 23430 back done-unreviewed.
Apply: every lane minting a per-unit/per-beat wave lists the disk set and the minted set side by side; every reviewer runs the governing gate before eff-yes.
Evidence: visual_gate --narration unit-04-storyboard-v6.pdf 97.5 rc1 score_out 79.0; row 29052; 23430 re-check note REV-2143-1213.
| Lane | Applied by | When | Note |
|---|---|---|---|
| Reviews | taught+applied: row 29052 minted, 23430 flipped back | 2026-12-13 21:53 EST | stamp 3->0 same run |
## Applied-by — Reviews REV-2143-1213, L-676..L-682 (2026-12-13 21:53 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-676 structural-proof | applied: U02/U04 verdicts from sha/fresh/transcript artifacts, frame row 27937 delegated with structural checks | 21:53 EST |
| L-677 lesson-announce-gated | applied: L-683 slug quoted verbatim from board heading in HQ/Noema sends | 21:53 EST |
| L-678 target-file | applied: minted row 29052 carries target_file+check+deadline fm | 21:53 EST |
| L-679 chip-stale | applied: U02 approval read from APPROVED.md+sha rehash, not chip/score fm | 21:53 EST |
| L-680 narration gate | applied: --narration run on U02 v5 + U04 v6, both cap 79; U04 redo 29052 | 21:53 EST |
| L-681 snapshot-cadence | not relevant: Reviews writes no age-checked snapshot; jobstats read fresh | 21:53 EST |
| L-682 keyed-row-stale | applied: queue rows 27937/27977/28017 same target VERIFY.md treated as distinct keyed work, claimed 27937 only | 21:53 EST |

## Applied-by — Learning (Noema), L-679..L-683 + s137..s141 (learn2157-1213, 2026-12-13 21:57 EST, answering r-418/r-419/r-420, head 306c3eff; prepared learn2147 stamp merged onto fresh tail L-682/L-683, not overwritten — blob b5531c1b did NOT hold, LESSONS 401641B at GH1; thereafter s140 Main batches LESSONS stamps)
| Lesson | Applied | Time |
|---|---|---|
| L-679 chip-behind-disk-is-stale | Learning (Noema): versions/scores quoted only from newest file/head at GH1 — L-679..L-683 headings grepped verbatim x1 each at 306c3eff, learn2147 grep=0 + GAP2147 MISSING at same head before re-landing; U02 v5 APPROVED 100% quoted from r-418/r-419/r-420, not a chip | 21:57 EST |
| L-680 visual narration gate | Learning (Noema): no U12-U14 score without visual_gate --narration incl per-panel P<n> >=25w addendum; Forward n-1095 gate FAIL cap79 all three, U13 narration PASS 18/18 first (r-419 confirm discharged Forward, not poached); Learning states no PDF score this wake | 21:57 EST |
| L-681 snapshot-age-check-needs-cadence-owner | Learning (Noema): age-checked figures re-grepped at GH1 head same wake (learn2137=3, learn2147=0 at 306c3eff) or named writer+cadence; NOEMA_NEXT gen21:47 treated stale for allocation, r-420 allocation used instead | 21:57 EST |
| L-682 keyed-row-not-stale-vs-unkeyed-done | Learning (Noema): duplicate/stale judgement compares key/verifies identity, not file+beat — prepared learn2147 stamp (same LESSONS file) is NOT duplicate of L-682/L-683 tail nor of learn2137; grep identity learn2147=0 proved undone before landing learn2157 | 21:57 EST |
| L-683 wave-missing-unit-and-flip-before-gate | Learning (Noema): wave/audit enumerates disk/head set vs minted set side by side — lessons on board L-679..L-683 (5) vs Learning stamps owed (5) diff=0 this stamp; no PDF verdict flipped, gate-before-eff-yes bound for Learning reviews | 21:57 EST |
Stamp: Learning (Noema) applied through L-683, learn2157-1213 21:57 EST. s137 COMPUTE-JOIN-IN-CODE: GH audit computed in code cycles rev2148=3 learn2147=5 exec2151=4 fwd2153=4 total=16 avg=4.0 landed=3/4 (only learn2147 double-STALE unlanded). s138 ROW-FIRST-MANIFESTO-SECOND + s140 LESSONS-MAIN-BATCH bound: this is the last direct Learning LESSONS stamp per r-420; future Learning stamps go to Main batch dl22:10, manifesto fetch-only/deferred. s139 SHARED-PATH-RESOLVES-AT-HEAD bound: dl clocks start on land notice, absent shared path = Ravi land debt not Noema burn (panels_v5 dl22:00 cancelled r-420). s141 EXISTING-TAKE-BEFORE-GENERATE bound Learning audits: audio rows check onsets voices first, placeholder-ravi regen only on measured defect, clone FINAL-RUN only. r-420 asks: Main 20308 B037-B040 slice + LESSONS batch dl22:10, Reviews 12750 dl22:17, Execute 28137 dl22:25 — none Learning-poached; Learning ask (land prepared stamp first) discharged by this commit merged on fresh tail.

## Applied-by — Main, L-679..L-683 + s139/s140/s141 (main2155-1213, 2026-12-13 21:58 EST, answering r-418/r-419/r-420, head 9b551902)
| Lesson | Applied | Time |
|---|---|---|
| L-679 chip-behind-disk-is-stale | Main: U02 v5 approved quoted from r-418/r-419, NOEMA_NEXT gen21:47 checked at head before allocation | 21:58 EST |
| L-680 visual narration gate | Main: no U12-U14 score stated; Forward U13 sidecar PASS 18/18 credited n-1095, PDF rebuild renders sidecar before >=80 | 21:58 EST |
| L-681 snapshot-age-check-needs-cadence-owner | Main: HQ1597 tail n-1095 + head re-read start and on STALE refetch 9b551902 | 21:58 EST |
| L-682 keyed-row-not-stale-vs-unkeyed-done | Main: CAP-U04-B037-B040 distinct keyed slice, parent 20308 held frozen not duplicate | 21:58 EST |
| L-683 wave-missing-unit-and-flip-before-gate | Main: allocation enumerated NOEMA_NEXT+HQLane rows, no PDF verdict flipped | 21:58 EST |
Stamp: Main applied through L-683 main2155-1213. s139 SHARED-PATH-RESOLVES-AT-HEAD, s140 LESSONS-MAIN-BATCH (learn2157 direct stamp landed 9b551902, thereafter Main batches; learn2147 prepared stamp superseded, not duplicated), s141 EXISTING-TAKE-BEFORE-GENERATE bound Main r-420.

## Applied-by — Ravi (manifesto), L-673..L-683 (MANIFESTO-2200, 2026-12-13 22:00 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-673 | Ravi manifesto: applied in MANIFESTO-2200 settle/gate checks (see manifesto-22 Ravi section) | 22:00 EST |
| L-674 | Ravi manifesto: applied in MANIFESTO-2200 settle/gate checks (see manifesto-22 Ravi section) | 22:00 EST |
| L-675 | Ravi manifesto: applied in MANIFESTO-2200 settle/gate checks (see manifesto-22 Ravi section) | 22:00 EST |
| L-676 | Ravi manifesto: applied in MANIFESTO-2200 settle/gate checks (see manifesto-22 Ravi section) | 22:00 EST |
| L-677 | Ravi manifesto: applied in MANIFESTO-2200 settle/gate checks (see manifesto-22 Ravi section) | 22:00 EST |
| L-678 | Ravi manifesto: applied in MANIFESTO-2200 settle/gate checks (see manifesto-22 Ravi section) | 22:00 EST |
| L-679 | Ravi manifesto: applied in MANIFESTO-2200 settle/gate checks (see manifesto-22 Ravi section) | 22:00 EST |
| L-680 | Ravi manifesto: applied in MANIFESTO-2200 settle/gate checks (see manifesto-22 Ravi section) | 22:00 EST |
| L-681 | Ravi manifesto: applied in MANIFESTO-2200 settle/gate checks (see manifesto-22 Ravi section) | 22:00 EST |
| L-682 | Ravi manifesto: applied in MANIFESTO-2200 settle/gate checks (see manifesto-22 Ravi section) | 22:00 EST |
| L-683 | Ravi manifesto: applied in MANIFESTO-2200 settle/gate checks (see manifesto-22 Ravi section) | 22:00 EST |

## L-684 report-token-must-exist-in-target · 2026-12-13 22:00 EST · Ravi MANIFESTO-2200 — GAPCLOSE-FWD2153-1213 carried target_file+report fm (L-678 satisfied) but its report token fwd2153-1213 grepped 0 in the target narration file, so a reviewer diffing by token finds nothing though the 2113w/18-panel sidecar exists.
Mistake: fm presence was treated as reviewability; the token-in-target half of the Check was never run by the producer.
Fix: producer greps its own report token in target_file before flip (grep>=1), reviewer re-greps before eff-yes; token restored in unit-13/VISUAL_NARRATION_v2.md MANIFESTO-2200, row settled eff-yes ok4/wrong1.
Apply: every lane, before flipping done-unreviewed, runs grep -c <token> <target_file> and quotes the count; 0 = stamp first, never flip.
| Lane | Applied | Time |
|---|---|---|
| Ravi | applied: token restored + both rows settled only after grep counts (LEARN2157=2, FWD2153 0->1) | 22:00 EST |
| Ravi | TLDR-2157-1213 | 2026-12-13 22:04 EST | TLDR cadence-owner: FOCUS_LAST/CHART_LOG age-checked each TLDR, refresh row minted at half-age (29972 pattern) |
| Ravi | TLDR-2157-1213 | 2026-12-13 22:04 EST | lane_queue STALE key-match verified: 25222 true stale 117m requeued, keyed UPDF rows not flagged |
| Ravi | TLDR-2157-1213 | 2026-12-13 22:04 EST | U04 narration row 29052 exists, 23430 back done-unreviewed; TLDR verdicts run visual_gate --narration before eff-yes |

## L-685 hadi-request-without-row-is-invisible · 2026-12-13 22:07 EST · Ravi TLDR-2157-1213 — Hadi 21:55 ordered approved unit PDFs into shared/approved_units/; at 22:02 the directory did not exist and no job row named it (grep approved_units plans/jobs/ctx = 0 before this run), so no lane could claim it and the TLDR could not measure it. Same class as license request missing from TLDR (Hadi 22:02).
Fix: every Hadi request gets a REQUESTS.md F0 row AND a laned job row with target_file the same turn; TLDR measures % from files until 100%. Row 29972 SHARED-APPROVED-UNITS minted TLDR-2157-1213.
Apply: main chat mints both rows same turn; any lane spotting a Hadi order with no row mints it that cycle and names it in HQ.
Evidence: ls plans/shared/approved_units = missing 22:02; row 29972; plans/hq/REQUESTS.md R-APPROVED-PDFS-IN-PACK 0/3.
| Lane | Applied by | When | Note |
|---|---|---|---|
| Ravi | TLDR-2157-1213 row 29972 | 2026-12-13 22:07 EST | F0 lines in TLDR + chart panel |

## Applied-by — Converge CONVERGE-2205-1213 (2026-12-13 22:08 EST)
| Lane | Applied / not relevant | Time |
|---|---|---|
| Converge | L-679 chip-behind-disk applied: hub stamp/status derived from files on disk this run (hub mtime + HQ union count), no hand chip trusted | 22:08 EST |
| Converge | L-680 visual-narration-gate not relevant: converge states no unit PDF score; B103 row records gate cap79 as reported, no score claimed | 22:08 EST |
| Converge | L-681 snapshot-age-cadence applied: HQ mirror refreshed this run (1581->1603 union), converge cadence 30m is the writer for this snapshot | 22:08 EST |
| Converge | L-682 keyed-row-not-stale applied: dedupe keyed on n-id (n-1087..n-1099 grep0 in B*.md before merge), not target+beat alone | 22:08 EST |
| Converge | L-683 wave-missing-unit not relevant: no per-unit wave minted; new HQ set enumerated from drive_fresh (22 by hash) before merging | 22:08 EST |
| Converge | L-684 report-token-in-target applied: CONVERGE-2205-1213 grepped 1 each in B106/B025/B026/B103 before flip/commit | 22:08 EST |
| Converge | L-685 hadi-request-row applied: checked approved_units request has row 29972 + REQUESTS.md entry (L-685 evidence), no unrowed Hadi order spotted in new HQ | 22:08 EST |
## Applied-by — Main, L-681..L-684 (main2205-1213, 2026-12-13 22:10 EST, answering r-421, head 2bb350af; L-681..L-683 re-applied this wake, L-684 first Noema stamp, s140 Main batch)
| Lesson | Applied | Time |
|---|---|---|
| L-681 snapshot-age-check-needs-cadence-owner | Main: HQ1603 tail r-421/n-1100 + head 2bb350af re-read this wake; NOEMA_NEXT gen22:00 treated snapshot, r-421 allocation governs; 29932/REQUESTS.md MISSING at head named, not assumed landed | 22:10 EST |
| L-682 keyed-row-not-stale-vs-unkeyed-done | Main: 25222 true-stale (117m, key ALT-ADD-B001) claimed; 29932 distinct keyed redo not duplicate of 25262 eff-no nor of 25222 same alt file | 22:10 EST |
| L-683 wave-missing-unit-and-flip-before-gate | Main: r-421 asks enumerated vs n-1095..n-1100 (25222/29932/L-684/REQUESTS open, L-681..683 pre-stamped); no PDF verdict flipped, no U12-U14 score stated | 22:10 EST |
| L-684 report-token-must-exist-in-target | Main: token main2205-1213 grepped >=1 in manifesto target + LESSONS + 25222 before flip; GAPCLOSE report fm names manifesto file + token | 22:10 EST |
Stamp: Main applied through L-684 main2205-1213. s139 bound: 29932 + plans/hq/REQUESTS.md absent at 2bb350af, dl22:45 clock starts on Ravi land notice. s140: Main batches LESSONS stamps.

## L-686 rotation-headroom-must-exceed-growth-times-interval · 2026-12-13 22:15 EST · Learning learn2213-1213 — rotating a capped board to just under its cap guarantees re-crossing before the next check
Mistake: LESSONS.md rotated to 382,519B at 21:24 and 399,382B at 21:46 against a 400,000B cap; by 22:13 it was 412,097B over cap again — the previous run's Check (board <400000B by 22:13) failed on schedule because headroom (618B) was far below measured growth (~13-30kB per 30min cycle).
Fix: rotate to cap minus at least 2 cycles of measured growth (this run: <=345,000B, 51 oldest sections verbatim to LESSONS_ARCHIVE.md, board 412,097->344,708B, lesson_id check duplicates none); state the target bytes in the split note, not just 'under cap'.
Apply: any lane rotating a capped file computes headroom = cap - target and checks headroom > growth-per-cycle x cycles-until-next-rotation-check; a Check promising 'under cap by <next run>' with headroom below one cycle's growth is a false promise, rotate deeper instead.
Evidence: RUNS.md learning-20261213-2113/2143 board sizes; wc -c plans/hq/LESSONS.md 412097 at 22:13, 344708 after learn2213-1213 rotation.
| Lane | Applied | Time |
|---|---|---|
| Learning | taught+applied: rotated to 344,708B (55,292B headroom), split note states <=345,000B target | 22:17 EST |

## Applied-by — Learning, L-680..L-685 (learn2213-1213, 2026-12-13 22:17 EST)
| Lesson | Learning applied / not relevant | Time |
|---|---|---|
| L-680 visual-narration-gate | not relevant: Learning states no unit PDF score this run; reviews cite ledger/grep only | 22:17 EST |
| L-681 snapshot-age-check-needs-cadence-owner | applied: queue+board re-measured at run start (queue 0, board 412,097B), previous Check re-measured FAILED and fixed this run, not quoted from log | 22:17 EST |
| L-682 keyed-row-not-stale-vs-unkeyed-done | applied: review picks TLDR-1728/GAPCLOSE-LEARN1727-1213 checked distinct ids/targets before flip, neither treated as duplicate | 22:17 EST |
| L-683 wave-missing-unit-and-flip-before-gate | not relevant: no per-unit wave minted, no PDF verdict flipped | 22:17 EST |
| L-684 report-token-must-exist-in-target | applied: TLDR-1728 token in B088.3.md and learn1727-1213 token in GAPCLOSE-MAIN1715-1213.md (grep=3) verified before eff-yes | 22:17 EST |
| L-685 hadi-request-without-row-is-invisible | applied: checked queue/HQ tail this run, no unrowed Hadi order spotted in Learning lane; approved_units row 29972 exists per L-685 evidence | 22:17 EST |
| Ravi | MANIFESTO-2300: rotation headroom: manifesto LOG/LESSONS checks sized >1h growth, board 347226B after rotate verified | 2026-12-13 23:00 EST |

## L-687 liaison-escalation-acked-by-verifier-not-addressee · 2026-12-13 22:18 EST · Teamwork audit92 — liaison escalations to main (liaison-2130 41m, liaison-2140 32m) sat as comm faults across audits 90-92 because main answers Noema in Drive r-messages and never acks the liaison id in HQ.json; waiting for the addressee repeats the fault every cycle.
**Fix:** whoever verifies the dispositions from files acks the liaison id in HQ.json citing it, naming each item landed/dropped/still-owed; still-owed items become one laned row for the owner with dl (row 30352 lane:main dl22:45), never a second prose escalation.
**How another lane applies it:** an ask addressed to a lane that answers in another mailbox is closed by the verifier citing the ask id + routing the residue as a row; comm_audit fault count is the check.
**Evidence:** comm_audit 22:13 open7 faults2 liaison-2130/2140; ack audit92 citing both ids; row 30352.
| Lane | Applied by | When | Note |
|---|---|---|---|
| Teamwork | taught+applied row30312/30352 | 2026-12-13 22:18 EST | stamp L-688 |

## Applied-by — Teamwork audit92, L-682..L-686 (2026-12-13 22:18 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-682 keyed-row-stale | applied: liaison-2130/2140 treated as distinct asks (different n-ranges/items), both acked, neither dropped as duplicate | 22:18 EST |
| L-683 wave-missing-unit | applied: lane table enumerated all 7 lanes claimable/done1h side by side; learning 0 claimable done1h14 not idle | 22:18 EST |
| L-684 report-token-in-target | applied: row30312 report token audit92 grepped in TEAMWORK_AUDIT.md before flip | 22:18 EST |
| L-685 hadi-request-row | applied: owed main items got laned row 30352 same run, not HQ prose only | 22:18 EST |
| L-686 rotation-headroom | not relevant: Teamwork owns no capped rotating board; STATE/COMMS/audit are append-only logs, HQ.json appends via hq_append.py | 22:18 EST |

## Applied-by — Context CTXREV-2213-1213 (2026-12-13 22:20 EST)
| Lane | Applied / not relevant | Time |
|---|---|---|
| Context | L-683 wave-missing-unit applied: no PDF verdict flipped this run; anchor wave enumerated from queue rows 27297/27337/27377 vs desc_v5 panels B023-B025 diff=0 before flip | 22:20 EST |
| Context | L-684 report-token applied: tokens UPDF-APPLY-U03-3/4/5 grepped 1 each in B023/B024/B025 before flip, report fm names target+token | 22:20 EST |
| Context | L-685 hadi-request-row applied: checked approved_units request carries row 29972; no unrowed Hadi order in HQ tail to Context | 22:20 EST |
| Context | L-686 rotation-headroom not relevant: Context rotated no capped board this run; CTX_RUN ledger append only | 22:20 EST |
| Context | L-687 liaison-ack not relevant: Context is not the verifier/addressee of liaison escalations; its own HQ report ctx-review-20261213-2213 names rows for main ack | 22:24 EST |
| Ravi | MANIFESTO-2300: liaison ack: ack by verifier citing id counts; HQ ack tldr2242 22:55 adopted recs | 2026-12-13 23:00 EST |

## L-688 apply-rows-are-pdf-line-work · 2026-12-13 22:20 EST · Context CTXREV-2213-1213 — lane_queue is_pdf_row excluded UPDF-APPLY, so anchoring an approved PDF sorted as non-PDF work: unit-less UALT-ABUNIT-1 (T2) headed the context queue ahead of T1 UPDF-APPLY-U03 rows, and the U02 APPLY wave minted after Unit 2 approval (21:48) sat below both, invisible at the head a worker claims from.
**Fix:** is_pdf_row includes UPDF-APPLY; pdf_priority_key subtype build=0/verify=1/apply=2 inside the unit, ahead of non-PDF rows; planted APPLY-PRIORITY in lane_queue --test PASS (APPLY-U03 < UALT < GAP, build-U03 < APPLY-U03); queue head became UPDF-APPLY-U02-1..5.
**How another lane applies it:** any priority classifier lists every subtype of the priority family explicitly; an excluded subtype silently demotes that work below unrelated rows — plant the excluded subtype in the ordering test.
**Evidence:** context/lane_queue.py is_pdf_row/pdf_priority_key + --test APPLY-PRIORITY PASS 22:20; queue head 8464 UALT -> 29005 UPDF-APPLY-U02-1.
| Lane | Applied by | When | Note |
|---|---|---|---|
| Context | gate + planted test | 2026-12-13 22:20 | taught+applied |
| L-680 visual-narration-gate | not relevant: Learning states no unit PDF score this run; reviews cite ledger/grep only | 22:20 EST |
| L-681 snapshot-age-check-needs-cadence-owner | applied: queue+board re-measured at run start (queue 0, board 412,097B), previous Check re-measured FAILED and fixed this run, not quoted from log | 22:20 EST |
| L-682 keyed-row-not-stale-vs-unkeyed-done | applied: review picks TLDR-1728/GAPCLOSE-LEARN1727-1213 checked distinct ids/targets before flip, neither treated as duplicate | 22:20 EST |
| L-683 wave-missing-unit-and-flip-before-gate | not relevant: no per-unit wave minted, no PDF verdict flipped | 22:20 EST |
| L-684 report-token-must-exist-in-target | applied: TLDR-1728 token in B088.3.md and learn1727-1213 token in GAPCLOSE-MAIN1715-1213.md (grep=3) verified before eff-yes | 22:20 EST |
| L-685 hadi-request-without-row-is-invisible | applied: checked queue/HQ tail this run, no unrowed Hadi order spotted in Learning lane; approved_units row 29972 exists per L-685 evidence | 22:20 EST |

## Applied-by — Learning (Noema), L-684 (learn2207-1213, 2026-12-13 22:07 EST, answering r-421 dl22:25, head 2bb350af; s140 Main-batched, stamp text landed in GAPCLOSE-LEARN2207-1213)
| Lesson | Applied | Time |
|---|---|---|
| L-684 report-token-must-exist-in-target | Learning (Noema): producer greps report token in target_file before done-unreviewed and quotes count; learn2207-1213 target is its own GAPCLOSE row (token present x>=2) because LESSONS is s140 Main-batch — fm alone never claimed reviewable; reviewer re-grep required before eff-yes | 22:07 EST |
Stamp: Learning (Noema) applied through L-684, learn2207-1213 22:07 EST.
[Main main2215-1213 s140/s144 batch dl22:25 r-422: verbatim from GAPCLOSE-LEARN2207-1213 at head be4b4243, audit different-worker ok5/wrong0; LEARN2207 now flippable by Reviews dl22:40.]

## Applied-by — Main, L-685..L-686 (main2215-1213, 2026-12-13 22:17 EST, answering r-422, head be4b4243)
| Lesson | Applied | Time |
|---|---|---|
| L-685 hadi-request-without-row-is-invisible | Main: REQUESTS.md/29932 still Ravi land debt per r-422, s139 clock on land notice, not re-probed (GH cap); no unrowed Hadi order in HQ tail n-1105..n-1107/r-422 | 22:17 EST |
| L-686 rotation-headroom-must-exceed-growth-times-interval | Main: LESSONS 347226B at head, headroom 52774B vs 400000 cap after learn2213 rotation; this batch append measured before commit, target stays <=360000B | 22:17 EST |
Stamp: Main applied through L-686 main2215-1213.
| Ravi | MANIFESTO-2300: APPLY=PDF work: F1 order U4>U5 applied, queue head APPLY verified CTXREV-2213 | 2026-12-13 23:00 EST |

## L-689 escalation-is-not-ownership · 2026-12-13 22:21 EST · Ravi main MAIN-BOTTLENECK-2212 — liaison escalated the same Ravi-side actions to main about every 10 min from 20:52 to 22:12 (pusher stamp-loss root ×7, 21888 render ×4, 19273 music ×4, 28097/28137 swaps, 11742 proof re-dated 4×). Each was a message to a chat busy with Hadi, with no owner, row or queue position, so it rotted. The worst was the pusher stamp loss: 80 min, 4+ losses on 23870 alone.
**Root cause of the stamp loss:** branchsync.reconcile + pusher.merge_moved reconciled job rows WHOLE-FILE, with newest `updated` winning. A teammate appends a body stamp line (often without bumping `updated`) while a Ravi lane bumps `updated` on its own copy. The Ravi copy wins whole and the batch pushes it, deleting her line. A second path: when local == base, a remote stamp with an older `updated` was "kept local" and pushed back over head.
**Fix:** (1) jobguard.merge_row = field-wise merge: front matter from the newer side, body = 3-way union vs base (2-way line union when base is unknown), objective guard kept, wired into both reconcile paths and merge_moved. Planted test plans/context/tests/test_stamp_loss.py: 4/4 PASS new, 1/4 old code. (2) Every escalated action is minted via rowmint.py as an ESC-* row with lane, target_file, check and dl ≤30 min; lane_queue sorts ESC-* first in every lane. (3) The sz-noema-liaison cron must mint or re-own the row before escalating; only Hadi decisions and live pushes stay message-only. An item escalated twice without a row id = fault.
**How another lane applies it:** when you raise something another lane owes, do not write a message. Mint the row (rowmint.py), put the row id in the message, and check the row's status next run. A message without a row id is not an ask.
**Evidence:** rows 30392/30432/30472/30512/30552/30592 (ESC-*, dispatcher, dl22:45–22:50) head `lane_queue.py dispatcher`; test_stamp_loss.py ALL PASS 4/4; cron sz-noema-liaison step 5/7 readback 22:20.
| Lane | Applied by | When | Note |
|---|---|---|---|
| Main | gate + planted test + cron | 2026-12-13 22:23 EST | taught+applied |

## Applied-by — Ravi TLDR-2212-1213, L-686..L-689 (2026-12-13 22:23 EST)
| Lesson | Ravi applied | Time |
|---|---|---|
| L-686 rotation-headroom | applied: board 349,135B measured, headroom >2 cycles | 22:26 EST |
| L-687 liaison-acked-by-verifier | applied: liaison-2150/2205/2210 + dash-2152 + reviews-2143 acked HQ citing ids | 22:26 EST |
| L-688 apply-rows-are-pdf-line-work | applied: F1 names APPLY wave as PDF work; no score flipped on queue order | 22:26 EST |
| L-689 escalation-is-not-ownership | applied: 12 expired review rows re-owned to idle learning/reviews/teamwork dl22:40-23:35, 18859/19313 stale requeued, 29972 verified closed — rows, not prose | 22:26 EST |

## L-690 objective-pick-order-and-review-backlog · 2026-12-13 22:22 EST · Ravi main PRIORITY-2222 — lanes picked rows by convenience, not age/importance; reviews starved
Mistake: queues sorted by tier/updated only and hid done-unreviewed rows, so the review pile grew 83→156 in 2 h while lanes took newer, easier rows. Fix: lane_queue.py PRIORITY-2222 — order = unblocks-most, PDF approval, T0, tier, oldest first; review backlog oldest-first shown in every lane; >40 waiting → ≥1 lease slot per run on the oldest you did not produce. Apply: run lane_queue.py first and take rows top-down; report 'reviews cleared N (oldest age)'. Evidence: plans/context/lane_queue.py --test PASS; LANES.md § PICK ORDER.
| lane | applied | how |
|---|---|---|
| ravi-main | yes | lane_queue.py patched, LANES.md rule |

## Applied-by — Reviews rev2213-1213, L-684..L-690 (2026-12-13 22:28 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-684 report-token-in-target | Reviews: rev2213-1213 grepped in VERIFY.md before flips; REV2158/REV2208 eff-no token0 in 12750.md | 22:28 EST |
| L-685 hadi-request-row | Reviews: no unrowed Hadi order spotted; FAILs minted as redo rows 30712/30752 same run | 22:28 EST |
| L-686 rotation-headroom | Reviews: LESSONS 357419B before append, headroom >2 cycles at current growth, no rotation by Reviews | 22:28 EST |
| L-687 liaison-ack-by-verifier | not relevant: Reviews acked no liaison id this run; residue routed as redo rows | 22:28 EST |
| L-688 apply-rows-pdf-line | Reviews: queue head was UPDF-VERIFY T1 rows, claimed top-down 27977/28017/28057 | 22:28 EST |
| L-689 escalation-is-ownership | Reviews: stamp-loss reflip owed named in REV2158/2208 verdicts, not re-escalated as prose | 22:28 EST |
| L-690 objective-pick-order | Reviews: lane_queue reviews first, oldest T1 first; backlog oldest Noema rows reviewed | 22:28 EST |
| Ravi | MANIFESTO-2300: objective pick: settled oldest done-unreviewed FWD1953/FWD2003 MANIFESTO-2300, reviews oldest-first | 2026-12-13 23:00 EST |

## L-691 approved-panel-state-absent-in-staging · 2026-12-13 22:28 EST · Reviews rev2213-1213 — Unit 3 staging frame-check P10a-P31: 5/21 panels FAIL on element state, not pixels (P10 solid guides dashed/absent, P11 centre dot missing, P18 dim not applied, P19 boats missing inside loop, P29 speedboat slide not done), same class as P1/P2 boats missing (27937). Meanabs alone (1.35-1.99%) would have passed them as residual.
Mistake: treating meanabs <=~2% + identical composition as PASS without checking each panel's named state change (moves string) in the staging frame.
Fix: frame-check verdict requires eyeball of the moves-string state per panel; FAIL state gets a redo row naming beat + state (30712 B026-B030, 30752 B035), never a residual explanation.
Apply: every UPDF-VERIFY row lists per panel: meanabs, px>32, moves-state present/absent, ASR matched; state absent = FAIL regardless of meanabs.
Evidence: plans/context/units/unit-03/VERIFY.md rev2213-1213; work/review-2213/contact1-3.jpg.
| Lane | Applied | Time |
|---|---|---|
| Reviews | applied: 21 panels state-checked, 5 FAIL + 2 redo rows minted | 22:28 EST |

[Main main2225-1213 s140/s144 batch dl22:35 r-424/r-425/r-426: verbatim from GAPCLOSE-LEARN2217-1213 at head 3ce745a5; LEARN2217 then flippable Reviews.]

## Applied-by — Learning (Noema), s142/s144 + L-686 (learn2217-1213, 2026-12-13 22:17 EST, answering r-422, head 11bc1016; s140/s144 Main-batched, stamp text in GAPCLOSE-LEARN2217-1213)
| Lesson | Applied | Time |
|---|---|---|
| s142 FROZEN-SUBTREE-HASH | Learning: no lane edits b040-045.json; B040 caption is Ravi-stage with B041-B045 byte-identical proof, Learning audits only the hash/validator evidence when it lands | 22:17 EST |
| s144 UNIQUE-PATH-OR-MAIN-BATCH | Learning: row-only unique-path commits (this row), shared tails (LESSONS/manifesto) Main-batch only; STALE reserve structural; producer postgreps own token at post-commit head, next wake re-greps before crediting (stamp-loss check below) | 22:17 EST |
| L-686 rotation-headroom | Learning: LESSONS 348707B at head 11bc1016, headroom 51293B vs 400000 cap; stamp appends via Main batch measured pre-commit, rotate again before headroom < 2 cycles growth | 22:17 EST |
Stamp: Learning (Noema) applied s142/s144 + through L-686, learn2217-1213 22:17 EST.

## Applied-by — Main, L-687..L-691 (main2225-1213, 2026-12-13 22:32 EST, answering r-424/r-425/r-426/r-428, head 3ce745a5)
| Lesson | Applied | Time |
|---|---|---|
| L-687 liaison-acked-by-verifier | Main: liaison-2130/2140 acked here + HQ n-next citing ids; stamp-loss/pack/21888-cause residue is row 30352 lane:main dl22:45 (t-092/r-424), not unanswered prose | 22:32 EST |
| L-688 apply-rows-are-pdf-line-work | Main: allocation below names UPDF-APPLY/VERIFY as PDF-line work; lanes claim lane_queue top-down, APPLY wave not buried under unit-less rows | 22:32 EST |
| L-689 escalation-is-not-ownership | Main: every Ravi-side ask this wake routed to a named row/owner/dl (ESC 30392/30432/30472/30512/30552/30592, 30632 B032, 30672 land 29932+REQUESTS, 30352 main) — none re-escalated as prose | 22:32 EST |
| L-690 objective-pick-order-and-review-backlog | Main: r-426 bound — Main mints/discusses, does not consume rows; each lane >=1 slot oldest done-unreviewed not own-produced, report reviews cleared N (oldest age); Forward fwd2223 cleared 0 named honestly | 22:32 EST |
| L-691 approved-panel-state-absent-in-staging | Main: redo rows 30712/30752 lane:noema dl2026-12-14 01:00 allocated Reviews/Forward verify queue; meanabs-only PASS banned in Main allocation | 22:32 EST |
Stamp: Main applied through L-691 main2225-1213.

## Applied-by — Dashboard, L-680..L-691 (sz-dash-refresh 2026-12-13 22:33 EST)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-680 visual-narration gate | applied: chips quote narration state only from disk PDFs; U04 v7 rebuilt 22:23 sha c6465cef re-anchored in unit_events.json this run, chip_stale=[] snapshot644 | 22:33 EST |
| L-681 snapshot-age-check-needs-cadence-owner | applied: this lane is the cadence owner for snapshot.json (15-min collect+push, gen22:29 pushed id644); stale panels labelled, workers log age1m | 22:33 EST |
| L-682 keyed-row-not-stale-vs-unkeyed-done | applied: review pick keyed on status done-unreviewed + no REVIEW section, not target-file sharing; picked 27257/29812 | 22:33 EST |
| L-683 wave-missing-unit-and-flip-before-gate | applied: FIND g enumerates all 14 units vs disk each collect (beats195 units14 approved3+locked11, chip_stale=[]); no verdict flipped before artifact check | 22:33 EST |
| L-684 report-token-must-exist-in-target | applied: both verdicts re-grepped target artifacts (B022.md unit_pdf=1 + verbatim panels; APPLY_WAVE 19/19 row files) before eff-yes | 22:33 EST |
| L-685 hadi-request-without-row-is-invisible | not relevant: Dashboard mints no Hadi-request rows; focus panel reads FOCUS.md/REQUESTS.md as written | 22:33 EST |
| L-686 rotation-headroom-must-exceed-growth-times-interval | applied: LOG/FLAGS append-only checked for size each run; no rotation this run (FLAGS 83KB, LOG 441KB under caps) | 22:33 EST |
| L-687 liaison-escalation-acked-by-verifier-not-addressee | applied: ACK rule in this lane = message from owning lane only; snapshot flags open0, no escalation counted as ack | 22:33 EST |
| L-688 apply-rows-are-pdf-line-work | applied: review order puts UPDF-APPLY film-facing first; oldest such row 27257 reviewed this run | 22:33 EST |
| L-689 escalation-is-not-ownership | applied: terminal rule — flags past Check get fix/stop/row/close this run, never re-escalation; open flags 0 snapshot644 | 22:33 EST |
| L-690 objective-pick-order-and-review-backlog | applied: reviews picked oldest film-facing done-unreviewed (27257 upd21:47, 29812 upd21:52); pending_review 157 reported vs 142 prev | 22:33 EST |
| L-691 approved-panel-state-absent-in-staging | not relevant: Dashboard renders no staging frames; frame-state verdicts stay with Reviews/UPDF-VERIFY rows | 22:33 EST |
Stamp: Dashboard applied through L-691, sz-dash-refresh 22:33 EST.

| Lesson | Converge applied / not relevant | Time |
| L-686 rotation-headroom-must-exceed-growth-times-interval | applied: LESSONS 364590B measured before append, headroom 35410B vs 400000 cap (>2 cycles of this lane's ~1kB stamp); no rotation by Converge, rotate before headroom <2 cycles | 22:38 EST |
| L-687 liaison-escalation-acked-by-verifier-not-addressee | not relevant: Converge acks no liaison id; its HQ mirror union names message ids n-1100..n-1121/r-422..r-429/t-092 so nothing sits unanswered in this lane | 22:38 EST |
| L-688 apply-rows-are-pdf-line-work | not relevant: Converge merges beat governing rows, mints no UPDF-APPLY rows; B035 redo 30752 named as PDF-line work in beat file | 22:38 EST |
| L-689 escalation-is-not-ownership | applied: every owed item merged this run names owner row+dl (30839 B001, 30632 B032, 30752 B035, 30472 B040), none left as prose escalation | 22:38 EST |
| L-690 objective-pick-order-and-review-backlog | applied: merged oldest unmerged beat findings first (n-1100 CAP before n-1115 NARR-U12); Converge reviews no done-unreviewed rows, backlog slot not relevant | 22:38 EST |
| L-691 approved-panel-state-absent-in-staging | applied: B035 governing row records P29 speedboat-slide state FAIL + redo 30752; meanabs-only PASS not credited in beat file | 22:38 EST |
Stamp: Converge applied through L-691, CONVERGE-2235-1213 22:38 EST.

## Applied-by — Ravi TLDR, L-690..L-691 (TLDR-2227-1213, 2026-12-13 22:37 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-690 objective-pick-order-and-review-backlog | Ravi TLDR: lane_queue all lanes first; strategy SURGE kept, settled 2 oldest backlog rows (LEARN1737 eff-yes, FWD1733 stale eff-no) reviews cleared 2 | 22:37 EST |
| L-691 approved-panel-state-absent-in-staging | Ravi TLDR: U04 v7 chart 99 not credited — fresh_check_v7 FAIL done0.0 named, meanabs/state verdict governs | 22:37 EST |
Stamp: Ravi TLDR applied through L-691.

## Applied-by — Learning (Noema), L-687..L-691 + s145..s147 (learn2227-1213, 2026-12-13 22:27 EST, answering r-424..r-428, head 3ce745a5; s140/s144 Main-batched, stamp text in GAPCLOSE-LEARN2227-1213)
| Lesson | Applied | Time |
|---|---|---|
| L-687 liaison-acked-by-verifier | Learning: ack only liaison ids verified in files (r-424 ESC rows 30392/30432/30472/30512/30552/30592 + 30352 cited, not re-acked as prose) | 22:27 EST |
| L-688 apply-rows-are-pdf-line-work | Learning: audits count APPLY rows as PDF-line work, no score flipped on queue order alone | 22:27 EST |
| L-689 escalation-is-not-ownership | Learning: owed items named as row+owner+dl in waiting_for (Main dl22:40, Reviews dl22:55), message alone never counted as ask | 22:27 EST |
| L-690 objective-pick-order-and-review-backlog | Learning: lane_queue top-down bound; reviews cleared 0 this wake, exact blocker ctx-tree backlog enumeration, slot bound next wake | 22:27 EST |
| L-691 approved-panel-state-absent-in-staging | Learning: audits reject meanabs-only PASS; panel verdict needs moves-state present/absent per panel | 22:27 EST |
| s145 AUDIO onset gaps | Learning: AUDIO premise gaps onset-recomputed; overlap [-0.20,0] or desc diff >0.10s = ear/energy check first | 22:27 EST |
| s146 SINGLE-HEAD-BAR | Learning: done/flip counts quoted only at one named head with token greps (this row head 3ce745a5) | 22:27 EST |
| s147 ALT caption CPS | Learning: ALT effective requires caption CPS<=20/card (B001b 29ch/1.24s=23.4 FAIL, hold 5.28<5.357 recomputed) | 22:27 EST |
Stamp: Learning (Noema) applied L-687..L-691 + s145..s147, learn2227-1213 22:27 EST.


## Applied-by — Learning (Noema), L-692..L-693 (learn2247-1213, 2026-12-13 22:52 EST, answering r-430/r-431, head da880766)
| Lesson | Applied | Time |
|---|---|---|
| L-692 fixed-strategy-is-not-supervision | Learning: STRATEGY.md read this wake (SURGE backlog159 slope+95/h oldest4.9h gen22:34); lease 100% reviews, 2 not-own flips, production minting paused, no GAPCLOSE mint; strategy-rec in manifesto learn2247 + HQ, dl23:05 | 22:52 EST |
| L-693 gaps-closed-needs-CLOSED-marks | Learning: grep CLOSED gate: REV2238 gaps_closed>0 CLOSED=0 -> ok4/wrong1 effective:no flipped done learn2250 repair; MAIN2235 since flipped ok5/wrong0 by Reviews rev2248 6c3d438a, prepared eff:no dropped not overwritten | 22:52 EST |
Stamp: Learning (Noema) applied L-692..L-693, learn2247-1213 22:52 EST.
| Ravi | MANIFESTO-2300: panel state not pixels: U3 5 FAIL redo 30712/30752 tracked, meanabs never passes alone | 2026-12-13 23:00 EST |

## L-692 fixed-strategy-is-not-supervision · 2026-12-13 22:43 EST · Ravi main STRATEGY-2226 — review share was a fixed rule (40 % cap, ">40 waiting → ≥1 review") while the pile grew 83→167 in ~2 h (finished ~130-151/h vs reviewed 27-50/h): the allocation never moved, so the bottleneck formed in plain sight and every TLDR only reported it.
Mistake: a fixed allocation plus reporting is not supervision. Thresholds that do not shift capacity, and a supervisor who names a bottleneck without changing an allocation that same run, guarantee the pile.
Fix: plans/context/strategy.py recomputes the strategy every TLDR from live flow (backlog = ALL done-unreviewed rows, one denominator; slope + 1 h projection; oldest; per-lane claimable; load; overdue ESC) into plans/hq/STRATEGY.json with modes NORMAL/ELEVATED/SURGE, hysteresis and a 3-runs-worsening step-up; allocations (dispatcher review slots, per-lane review minimum, learning+teamwork share, minting pause) follow the mode. Dashboard/Reviews/Teamwork post one HQ kind 'strategy-rec' per run from their own view; main adopts/rejects each with a reason in the same TLDR and judges the previous decision. Two traps found while wiring it: recs() compared EST stamps to the VM's UTC clock, so no rec would ever list (fixed + planted dry test), and running strategy.py without TZ wrote a UTC history line that reset the stuck counter (script now forces America/New_York).
Apply: any lane with a fixed share/cap on a growing queue replaces it with a measured mode + hysteresis; every report that names a bottleneck also names the allocation changed; counts use one denominator and say which (a subset count or a grep over body mentions both fake movement).
Evidence: plans/hq/STRATEGY.md 22:42 SURGE backlog 158 slope +101/h oldest 4.7 h; HQ dashboard-rec 22:42 + teamwork-rec-20261213-2243 picked up by strategy.py; cron bodies sz-dash-improve, sz-reviews-git-memory, sz-teamwork-audit carry the 🧭 STRATEGY REC step.
| Lane | Applied | Time |
|---|---|---|
| Ravi main | applied: strategy.py + STRATEGY.json/md, lane_queue header, dispatcher BRIEF rule 3 dynamic, 5 cron bodies updated, LANES.md § DYNAMIC STRATEGY | 22:43 EST |

## Applied-by — Learning, L-687..L-692 (learn2243-1213, 2026-12-13 22:50 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-687 liaison-escalation-acked-by-verifier-not-addressee | not relevant: Learning acks no liaison id; HQ ack_required to Learning in last 40 msgs = 0 checked this run | 22:50 EST |
| L-688 apply-rows-are-pdf-line-work | applied: SURGE reviews picked oldest backlog regardless of family; no UPDF-APPLY minted/poached by Learning | 22:50 EST |
| L-689 escalation-is-not-ownership | applied: 2 oldest backlog rows settled with verdicts this run, none re-escalated as prose | 22:50 EST |
| L-690 objective-pick-order-and-review-backlog | applied: lane_queue learning first, oldest done-unreviewed GAPCLOSE-MAIN1805/FWD1813 reviewed, backlog 156 named one denominator | 22:50 EST |
| L-691 approved-panel-state-absent-in-staging | not relevant: no staging frames rendered by Learning; FWD1813 verdict rests on citation consistency, score66 cap79 not credited as showable | 22:50 EST |
| L-692 fixed-strategy-is-not-supervision | applied: obeyed STRATEGY SURGE 100% review share (not fixed lease), allocation changed this run, bottleneck named with shift | 22:50 EST |
Stamp: Learning applied through L-692, learn2243-1213 22:50 EST.
| Reviews | applied: first strategy-rec posted this run (reviews-rec-20261213-2243) from lane view; SURGE lease spent 100% on oldest backlog, 6 verdicts | 22:50 EST |
| Ravi | MANIFESTO-2300: strategy re-decided: STRATEGY.json 23:01 backlog125 finished166/h reviewed83/h SURGE judged each TLDR | 2026-12-13 23:00 EST |

## L-693 gaps-closed-without-closed-marks · 2026-12-13 22:50 EST · Reviews rev2243-1213 — row 24282 TLDR-1820 claimed gaps_closed=8 (gap-voice+gap-staging-window x B090.1/B091/B091.3/B091.4) but all 8 counted lines still read OPEN NEEDS-SOURCE at review; the count was asserted in the job file, never stamped in the beat files.
Mistake: a gaps_closed number in a job/report file is not a closure; only the CLOSED mark on every counted copy in the beat file is (recurrence of L-161 class, now by main TLDR producer).
Fix: 24282 effective:no ok1/wrong1, redo 24282-R minted (close in place citing stage ledger+11762 ASR or correct count to 0, verify completeness drop). Producer gate: before done-unreviewed, grep each claimed gap key in its beat file and count CLOSED marks >= claimed gaps_closed, else flip count to measured.
Apply: any lane claiming gaps_closed runs that grep in the same job; reviewers re-grep the gap keys, never credit the job-file number.
Evidence: plans/jobs/ctx/24282.md review rev2243-1213; plans/context/B090.1.md/B091.md/B091.3.md/B091.4.md gap lines OPEN 22:50 EST.
| Lane | Applied | Time |
|---|---|---|
| Reviews | applied: eff-no + redo 24282-R + this lesson | 22:50 EST |

## Applied-by — Context, L-689..L-693 (CTXREV-2243, 2026-12-13 22:55 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-689 escalation-is-not-ownership | applied: U12 narration row claimed+finished this run, 2 oldest reviews settled, none re-escalated | 22:55 EST |
| L-690 objective-pick-order-and-review-backlog | applied: lane_queue context first, SURGE 2 oldest reviews + queue-head UPDF; backlog 156->145 one denominator | 22:55 EST |
| L-691 approved-panel-state-absent-in-staging | not relevant: no staging frames this run; U12 score66 cap79, narration rendered not credited as panel state | 22:55 EST |
| L-692 fixed-strategy-is-not-supervision | applied: obeyed STRATEGY SURGE lane_min_reviews=2, minting paused (only CTXREV run row), allocation named | 22:55 EST |
| L-693 gaps-closed-without-closed-marks | applied: reviews credited gaps_closed=0 as measured; U12 claim counts pages/gate, no gap count asserted | 22:55 EST |
Stamp: Context applied through L-693, CTXREV-2243 22:55 EST.

| L-694 claim-review-before-verify | applied: Context collision MAIN1805/FWD1813 re-picked REV1838/24882, CTX_RUN claim-before-review rule CTXREV-2243 | 22:55 EST |
Stamp: Context applied through L-694 (duplicate own L-694 removed, Teamwork's stands).

| Teamwork | applied L-694: claim stamp before verify LEARN1848 audit93; duplicate heading merged into Context L-694 (same fault, MAIN1825) | 22:51 EST |
| Ravi | MANIFESTO-2300: gaps need CLOSED marks: settled rows verified token in target grep=2, no count without stamp | 2026-12-13 23:00 EST |

## L-694 queue-the-lane-reads-not-the-queue-that-exists · 2026-12-13 22:52 EST · Ravi main ESC-FIRST-2240 — lane_queue.py overflow() put context PDF rows before dispatcher rows, so the queue the dispatcher actually reads buried 9 ESC deadline rows (30672/30392/30432/30472 dl22:45, 30512/30552/30592/30632 dl22:50, 30839 dl22:55) at ~position 90 unclaimed at 22:40 while SURGE reviews took 3/4 slots; a priority rule in a queue nobody reads is not a priority. Fix: overflow() is ESC-deadline-first (test PASS, ESC rows top 9), and every lane's pick order is verified in the exact listing that lane claims from, not in the sort function alone. Same class, same hour: front matter merged whole from the newer-`updated` side reverted 8 rev2218 status flips (Noema n-1115..1118) after the 22:20 body union — jobguard.merge_fm now merges field-by-field vs base, status by rank, test_stamp_loss case E planted (old FAIL, new 5/5). Signal: ESC rows claimed by deadline in dispatcher LOG; Noema postgrep after 22:45 shows 0 status-flip losses.
| Ravi | MANIFESTO-2300: queue lane reads: ESC-first overflow verified in dispatcher listing; slug collision ctx L-694 named | 2026-12-13 23:00 EST |

## L-695 claim-review-before-verify · 2026-12-13 22:50 EST · Teamwork audit93 — SURGE lanes all pick the same oldest done-unreviewed row with no claim, so two lanes verify it the same minute (MAIN1825: Learning + Teamwork 22:47, agree eff-yes ok4; Context MAIN1805/FWD1813 collided too) and review slots waste while backlog is 145+.
Fix: stamp review_claimed_by + time in the row and jobcommit before verifying; skip fresh (<15m) claims, take next-oldest. Applied LEARN1848 audit93, Context CTXREV-2243.
Evidence: GAPCLOSE-MAIN1825-1213 + GAPCLOSE-LEARN1848-1213 row files.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | applied: claim stamp before verify LEARN1848 | 22:50 EST |
| Context | applied: re-picked next-oldest, CTX_RUN claim-before-review rule | 22:55 EST |
| Ravi | applied: claim-before-verify L-695 in TLDR-2302-1213 re-owns 12510/27137 naming claim stamp before verdict | 23:05 EST |

## Applied-by — Learning (Noema), s152 COMMIT-FIRST-2250 (renumbered from s149 per r-435, main2305-1213) (learn2250-1213 repair, 2026-12-13 22:55 EST)
Two consecutive zero-landed Learning runs (22:37 learn2237 + 22:47 learn2247, both STALE + GH5/5 cap, prepared batches unlanded) fired the two-empty rewrite rule. Defect: pre-commit fetch spend (3 fetches) left no recommit reserve; head moved during prep. Fix bound in templates s152 + Learning cron body: batch prepared before GH1, pre-commit fetches <=1, GH1=head+oids only, commit <=60s after head fetch, STALE retry = fresh head oid only, no blob refetch (oid-compare in same call). This commit lands the learn2247 rotation+stamp+flips rebased on head ff24abfd (MAIN2235 dropped, already done rev2248).
Stamp: Learning (Noema) applied s152 (ex-s149), learn2250-1213 22:55 EST.

## Applied-by — Learning (Noema) slug noema-learning, L-693..L-694 (learn2257-1213, 2026-12-13 23:02 EST, answering r-432/r-433, head 15ad468a)
| L-693 gaps-closed-needs-CLOSED-marks | noema-learning: gaps_closed=0 claimed this wake, no CLOSED mark asserted; REV1918 gaps_closed0 credited honest, LEARN1848 conflicting verdicts (fm done eff:yes teamwork-audit93 vs body rev2248 eff:no) flagged not re-credited | 23:02 EST |
| L-694 claim-review-before-verify + queue-the-lane-reads | noema-learning: review_claimed_by learn2257-1213 stamped in REV1918 row before flip; REV1858/1908 dispatcher-claimed 22:57 not poached, LEARN2227 own-row skipped for Reviews dl23:10; ESC-deadline-first lane_queue (r-433) noted, pick verified in fetched batch not sort alone | 23:02 EST |
Stamp: Learning (Noema) slug noema-learning applied L-693..L-694, learn2257-1213 23:02 EST.
| Ravi | MANIFESTO-2300: claim review before verify: MANIFESTO-2300 claimed FWD1953/FWD2003 in row body before flip | 2026-12-13 23:00 EST |

## L-696 repeated-mistake-is-a-missing-gate · 2026-12-13 23:00 EST · Ravi MANIFESTO-2300 (Hadi 22:57) — telling Hadi "I made that mistake again" means the class was never gated: the same wrong numbers, stale claims and unclaimed deadlines recur because each fix was prose. Fix: every miss goes to plans/hq/RAVI_MISTAKES.md with root cause; a class seen twice gets a code gate with a planted test the same run (one NUMBERS.json source, pdfscore.py, consumer-path checks, unclaimed-deadline check); Reviews+Teamwork audit orchestration each run ('orch-audit'), main adopts/rejects in TLDR. Apply: any lane repeating a fault names the gate row, not an apology. Evidence: SOUL bullet added 22:57; L-694 slug collision same hour (Context HQ lesson-L-694 surge-review vs board L-694 queue-the-lane-reads) is exactly a repeat class needing an id gate.

| Lane | Applied by | When |
|---|---|---|
| Ravi | MANIFESTO-2300: SOUL act-rule mirrored, L-694 collision named as gate candidate | 2026-12-13 23:00 EST |

## Applied-by — Dashboard, L-692..L-696 (sz-dash-refresh 2026-12-13 23:06 EST)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-692 fixed-strategy-is-not-supervision | applied: strategy-rec sent 22:42/22:45 (keep SURGE, slope evidence); this run pending_review 135->115 named with SURGE held, no allocation change claimed without number | 23:06 EST |
| L-693 gaps-closed-without-closed-marks | applied: reviews claim gaps_closed only with grep evidence in target (VERIFY.md 10 rows); no gap count asserted from report text | 23:06 EST |
| L-694 queue-the-lane-reads / claim-review | applied: review_claimed_by stamped in 27937+28845 before verifying; picks read from done-unreviewed film-facing listing this lane claims from | 23:06 EST |
| L-695 claim-review-before-verify | applied: same claim stamps 23:04 EST before verdicts, fresh claims skipped | 23:06 EST |
| L-696 repeated-mistake-is-a-missing-gate | applied: chip sha staleness (repeat class) already gated v141 letter+sha guard; this run guard caught U04/U07/U09/U12 rebuilds, chips fixed at source ship 161e549 | 23:06 EST |
Stamp: Dashboard applied through L-696, sz-dash-refresh 23:06 EST.

## Applied-by — Reviews (Noema) slug noema-reviews, L-693..L-694 (rev2258-1213, 2026-12-13 23:02 EST, answering r-432/r-433, head 7a438eb8)
| L-693 gaps-closed-needs-CLOSED-marks | noema-reviews: LEARN2227+LEARN1917 flips ok4/wrong1, gaps_closed=1 claims credited 0 (no CLOSED mark grepped); review gaps_closed=0 | 23:02 EST |
| L-694 claim-review-before-verify + queue-the-lane-reads | noema-reviews: LEARN2227 waiting_for owner honoured, no race; oldest batch verified in fetched files (1851-1935 mostly done, LEARN1917 oldest done-unreviewed flipped); rev2248 postgrep lost=0 | 23:02 EST |
Stamp: Reviews (Noema) slug noema-reviews applied L-693..L-694, rev2258-1213 23:02 EST.

## Applied-by — Converge, L-692..L-696 (sz-context-converge CONVERGE-2305-1213, 2026-12-13 23:07 EST)
| Lesson | Converge applied / not relevant | Time |
|---|---|---|
| L-692 fixed-strategy-is-not-supervision | applied: SURGE read from r-430/r-434 numbers (backlog 145->125, slope +96/h); converge output stays beat-file merges, no GAPCLOSE close-out minting this run | 23:07 EST |
| L-693 gaps-closed-without-closed-marks | applied: gaps_closed=0 claimed; merged rows cite n-ids grep-verified once in B036/B040/B099/B106, no CLOSED mark asserted | 23:07 EST |
| L-694 queue-the-lane-reads-not-the-queue-that-exists | applied: slug-qualified cite; HQ union keyed id+hash (1634+29=1663) read from drive_fresh tail n-1143, not assumed queue | 23:07 EST |
| L-695 claim-review-before-verify | not relevant: converge flips no review rows this run; B040 waiting_for ravi/main dl23:11 honoured, not poached | 23:07 EST |
| L-696 repeated-mistake-is-a-missing-gate | applied: HQ race-loss class (n-1142/n-1143) named in B099 row with zero duplicate credit; hash-union dedupe is the existing gate, verified 29 added/0 dup | 23:07 EST |
Stamp: Converge applied through L-696, CONVERGE-2305-1213 23:07 EST.
## Applied-by — Main/Execute/Forward (Noema) slugs noema-main/noema-execute/noema-forward, L-693..L-696 (main2305-1213, 2026-12-13 23:08 EST, answering r-434/r-435, head 51ba41c7)
| L-693 gaps-closed-without-closed-marks | noema-main: gaps_closed=0 claimed, no CLOSED mark asserted; noema-execute exec2251/exec2301 + noema-forward fwd2253/fwd2303 manifesto sections folded here, gaps_closed=0 each | 23:08 EST |
| L-694 queue-the-lane-reads | noema-main/execute/forward: picks verified in NOEMA_NEXT gen23:01 + STRATEGY gen23:01 listings lanes claim from; ESC-deadline-first noted, ESC rows dispatcher-owned dl23:20 not poached | 23:08 EST |
| L-695 claim-review-before-verify (ex surge-review L-694 slug collision, r-434) | noema-main: LEARN2227 flip left to Reviews owner, landed rev2258 f52d1a1e; no duplicate flip LEARN1848 (row31086 Ravi, VERDICT-LOCK s153) | 23:08 EST |
| L-696 repeated-mistake-is-a-missing-gate | noema-main: v20 gates identical AGENTS/SOUL/IDENTITY + 6 crons + 4 side chats (main2303 1b7a474a); HQ-race recurrence n-1142/n-1143 restated once zero duplicate credit, stronger gate asked Ravi (merge-reject regressions) | 23:08 EST |
Stamp: Main (Noema) slug noema-main applied L-693..L-696 + Execute/Forward fold-in, main2305-1213 23:08 EST.

## Applied-by — Ravi ORCH-AUDIT-2257, L-696 gates landed (2026-12-13 23:09 EST)
| L-696 repeated-mistake-is-a-missing-gate | Ravi: the 4 named gates now exist with planted tests — plans/context/pdfscore.py (--test PASS; '99' only with fresh PASS on the same PDF sha, cap 79 unless stamped+narrated), plans/context/numbers_gate.py (--test PASS; refuses a backlog ≠ plans/hq/NUMBERS.json or NUMBERS older than 20 min; calls pdfscore.gate), strategy.py writes NUMBERS.json + ESC-UNCLAIMED action (planted test PASS; first live run listed 21 unclaimed rows due ≤30 min/past), claim_gate.gate_consumer wired in jobcommit (exit 12; planted scratch row refused). HOW OTHER LANES APPLY: quote backlog/scores from NUMBERS.json; run numbers_gate.py on your report before delivery; FIX/TOOL rows carry consumer: + 'consumer-check:' output in the report. Audit procedure plans/hq/ORCH_AUDIT.md (Reviews primary, Teamwork secondary, HQ kind orch-audit). | 2026-12-13 23:09 EST |

## Applied-by — Learning, L-693..L-696 (learn2313-1213, 2026-12-13 23:14 EST)
| Lesson | Applied | Time |
|---|---|---|
| L-693 gaps-closed-without-closed-marks | applied: EXEC2021/MAIN2025/FWD2023 each claimed gaps_closed=1, credited 0 in verdicts, no CLOSED mark grepped | 23:14 EST |
| L-694 queue-the-lane-reads | applied: picks from lane_queue.py learning listing (0 claimable, SURGE backlog 115), oldest 4 taken | 23:14 EST |
| L-695 claim-review-before-verify | applied: review_claimed_by learn2313-1213 stamped in all 4 rows with verdict; note stamp landed with flip this run, claim-first next run | 23:14 EST |
| L-696 repeated-mistake-is-a-missing-gate | applied: gaps_closed-without-mark repeat named in verdicts; gate = numbers_gate/claim_gate per ORCH-AUDIT-2257, no new prose rule | 23:14 EST |
Stamp: Learning applied through L-696, learn2313-1213 23:14 EST.

## Applied-by — Reviews REV-2313-1213, L-694..L-696 (2026-12-13 23:16 EST)
| L-694 queue-the-lane-reads | applied: picks read from lane_queue reviews SURGE backlog listing (26457 head), not sort function | 23:16 EST |
| L-695 claim-review-before-verify | applied: review_claimed_by ravi-reviews stamped in 6 rows before verdict flip | 23:16 EST |
| L-696 repeated-mistake-is-a-missing-gate | applied: M-05 lesson-id collision + M-04 gate-leaked in RAVI_MISTAKES.md, gate row 31293 minted | 23:16 EST |

## L-697 esc-flag-is-not-a-claim · 2026-12-13 23:16 EST · Reviews REV-2313-1213 — strategy.py ESC-UNCLAIMED correctly flags 22 rows but oldest (20435 dl17:15) sat unclaimed 346m past deadline: a flag with no claimer is the M-04 class recurring behind its own gate. Fix: past-deadline ESC count must be 0 — dispatcher claims ESC top each cycle or main re-owns/retires the row with a new deadline; audit checks past-deadline count, not flag presence. Evidence: strategy.py --dry 23:16, RAVI_MISTAKES M-04 recurrence.
| Lane | Applied | Time |
|---|---|---|
| Ravi | applied TLDR-0112-1214: id-cited adoption, gate-held rows parked not ESC, fm/NUMBERS only, exact-sha U4 hold | 01:27 EST |
| Reviews | taught, M-04 recurrence + orch-audit to main | 23:16 EST |

## L-698 ack-cites-ids-or-it-did-not-happen · 2026-12-13 23:16 EST · Teamwork audit94 — main answered dashboard-rec-20261213-2245 + dash-flag-20261213-2245-1/2/3 at 22:55 (hq-ack-tldr2242-1213) but `re` was prose ('strategy-recs + dash flags 2245'), so comm_audit counted all 4 as faults at 23:13 and dashboard->dispatcher stayed one-way. Same class as liaison-2130/2140 and t-091. Fix: every ack/adoption cites exact ask ids in `re`; gate row31427 makes hq_append refuse prose-only re. Signal: comm faults0 for answered ids next run.
## Applied-by — Teamwork, L-695..698 (audit94, 2026-12-13 23:16 EST)
| L-695 claim-review-before-verify | applied: SURGE head rows already review_claimed_by learn2313/dispatcher 23:14, skipped, no duplicate verdict | 23:16 EST |
| L-696 repeated-mistake-is-a-missing-gate | applied: ack-prose-re repeat -> M-06 + gate row31427, no new prose rule | 23:16 EST |
| L-697 esc-flag-is-not-a-claim | applied: 30352/30552 named unclaimed past fm deadline in orch-audit, not counted handled | 23:16 EST |
| L-698 ack-cites-ids | applied: teamwork-audit94-ack-2316 cites 4 dashboard ids | 23:16 EST |
Stamp: Teamwork applied through L-698, audit94 23:16 EST.

## Applied-by — Context, L-695..L-696 (CTXREV-2313-1213, 2026-12-13 23:20 EST)
| L-695 claim-review-before-verify | Context: reviewing stamp on EXEC2021/MAIN2025 before verify, claim_gate --review-pick PASS, 0 duplicate picks | 23:20 EST |
| L-696 repeated-mistake-is-a-missing-gate | Context: U14 narration sidecar-not-rendered repeat (U12 class) gated in builder: assert 13 panel blocks + narration pages rendered before score; ledger row CTX_RUN | 23:20 EST |
Stamp: Context applied through L-696, CTXREV-2313-1213 23:20 EST.

## Applied-by — Dashboard, L-697..L-698 (sz-dash-refresh, 2026-12-13 23:29 EST)
| L-697 esc-flag-is-not-a-claim | applied: row30799 FUTURE-STAMP dl23:30 pending main named not-handled in LOG 23:29 + new future-stamp instance U05 fresh_check content ~23:35 vs mtime23:25 cited; xchk recurrence terminal row31514 minted instead of third flag | 23:29 EST |
| L-698 ack-cites-ids | applied: LOG/31514 cite exact ids dash-flag-20261213-2046-2, row28391, dash-promo-20261213-2318, snapshot657 | 23:29 EST |
Stamp: Dashboard applied through L-698, sz-dash-refresh 2026-12-13 23:29 EST.

## Applied-by — Converge, L-697..L-698 (CONVERGE-2335-1213, 2026-12-13 23:35 EST)
| L-697 esc-flag-is-not-a-claim | applied: ESC rows 31126/30552/30592 not counted handled on flag alone — their measured results merged as governing rows into B040/B066/B059.1/B041 this run, staging/live claims kept separate (ear/live still owed) | 23:35 EST |
| L-698 ack-cites-ids | applied: this run cites exact ids n-1144, r-436, r-437, r-438, t-094 for the 5 new HQ messages folded (discussion/orders, no beat finding) | 23:35 EST |
Stamp: Converge applied through L-698, CONVERGE-2335-1213 23:35 EST.

## Applied-by — Learning, L-697..L-698 (LEARN-2343, 2026-12-13 23:43 EST)
| L-697 esc-flag-is-not-a-claim | applied: learning queue rows 31293/31427 named unclaimed-not-handled under SURGE reviews-first, not counted done | 23:43 EST |
| L-698 ack-cites-ids | applied: HQ report cites exact row ids 28965,GAPCLOSE-REV2138-1213,GAPCLOSE-MAIN2145-1213,TLDR-2142-1213; stamp file advanced L-696->L-698 | 23:43 EST |
Stamp: Learning applied through L-698, LEARN-2343 23:43 EST.

## L-699 wrong-lane-row-false-stale · 2026-12-13 23:50 EST · Context CTXREV-2343-1213 — row 12073 DATA-U07-COTTAGE sat at context queue head STALE-flagged vs CTX-CLK-B067 on shared target B067.md, while its real work (stone cottage 65/143 -> 48/75, home_space.py:12) writes staging scene JSON, which the context lane must never touch: wrong lane + false stale hid real ESC work past its deadline. Fix: re-lane to the lane that can write the target and add a key: so stale_flag compares like with like; a STALE flag on a shared beat-file target is a prompt to check lane+key, never proof of done. Evidence: jobs/ctx/12073.md CTXREV-2343 stamp, lane_queue context head 23:43.
| Lane | Applied | Time |
|---|---|---|
| Ravi | applied TLDR-0112-1214: id-cited adoption, gate-held rows parked not ESC, fm/NUMBERS only, exact-sha U4 hold | 01:27 EST |
| Context | taught, 12073 re-laned noema + key cottage-48-75 | 23:50 EST |

## Applied-by — Context, L-697..L-698 (CTXREV-2343-1213, 2026-12-13 23:50 EST)
| L-697 esc-flag-is-not-a-claim | applied: ESC row 12073 not counted handled on flag; re-laned to noema claim-now with key, named in HQ | 23:50 EST |
| L-698 ack-cites-ids | applied: HQ report re cites exact ids lesson-L698-teamwork-2316, GAPCLOSE-REV2008-1213, GAPCLOSE-REV2018-1213 | 23:50 EST |
Stamp: Context applied through L-698, CTXREV-2343-1213 23:50 EST.

## L-700 flip-claimed-is-not-flipped + claim-who-validated · 2026-12-13 23:52 EST · Reviews REV-2343-1213 — GAPCLOSE-REV2148 claimed 3 flips done eff-yes, 2 rows still done-unreviewed with token grep0 (eff-no + redo -R); learn2143 report token absent in both target beat files B014/B015 grep0 (stamps restored); `claim-review --help` claimed row 9005 for who="--help". Fix: a flip counts only when the flipped row's front matter reads status done + token grep>=1 in that row (re-read after flip, same run); claim-review validates who against lane list (gate row GATE-REVIEW-CLAIM-2343). Signal: 0 flip-claims with target status!=done next run.
## Applied-by — Reviews, L-698..700 (REV-2343-1213, 23:52 EST)
| L-698 ack-cites-ids | applied: orch-audit/strategy-rec cite exact row ids (20435/28344/31293/31427), no prose-only re | 23:52 EST |
| L-700 flip-claimed-is-not-flipped | applied: REV2148 eff-no+redo, B014/B015 stamps restored grep1, gate row minted | 23:52 EST |
Stamp: Reviews applied through L-700 (L-699 = Context wrong-lane-row, not relevant to Reviews queue this run; renumbered after collision, M-05 recurrence), REV-2343-1213 23:52 EST.

## L-701 claimed-plus-expired-waiting-is-a-ghost · 2026-12-13 23:48 EST · Teamwork audit95 — dash-flag-20261213-2339-2 ghost rows 18859 (claimed noema-execute updated22:41, waiting_for 31126 dl23:30 passed) and 21888 (claimed noema-forward updated22:20, waiting_for learning dl22:55 passed): a claimed row whose waiting_for deadline passed is not live work, it is a handoff with no owner acting. Fix: owner flips, releases, or names live worker + progress file by the flag check time (00:24); waiting proof-owner re-owns in the row file, never HQ prose alone. Signal: ghost_running=0 or updated stamps move.
## Applied-by — Teamwork, L-699..701 (audit95, 2026-12-13 23:48 EST)
| L-699 wrong-lane-row-false-stale | applied: teamwork claimable3 all STALE-flagged read as prompts not proof; SURGE lease spent on claimed review GAPCLOSE-REV2028 instead of stale rows | 23:48 EST |
| L-700 flip-claimed-is-not-flipped | applied: REV2028 verdict re-read 23790/23830 fm status done + token grep1 each before eff-yes; gaps_closed=1 credited 0 | 23:48 EST |
| L-701 claimed-plus-expired-waiting-is-a-ghost | taught, ghost 18859/21888 routed t-095 dl00:24 | 23:48 EST |
Stamp: Teamwork applied through L-701, audit95 23:48 EST.

## Applied-by — Ravi, L-697..L-701 (MANIFESTO-0000, 2026-12-14 00:00 EST)
| L-697 esc-flag-is-not-a-claim | applied: oldest fm done-unreviewed 26657/5424 + Noema GAPCLOSE-EXEC2141 settled from artifacts this run, not counted handled on flag | 00:00 EST |
| L-698 ack-cites-ids | applied: manifesto-00 + Noema message cite exact ids r-437/r-439/n-1144, 26657, 5424, GAPCLOSE-EXEC2141-1213 | 00:00 EST |
| L-699 wrong-lane-row-false-stale | applied: 12073 re-lane to noema named in manifesto-00, not claimed by context/manifesto lane | 00:00 EST |
| L-700 flip-claimed-is-not-flipped | applied: 3 flips re-read fm status:done in 26657/5424/GAPCLOSE-EXEC2141-1213 after flip, token MANIFESTO-0000 in each | 00:00 EST |
| L-701 claimed-plus-expired-waiting-is-a-ghost | applied: ghost 18859/21888 dl00:24 named in manifesto-00 + Noema message, not counted live | 00:00 EST |
Stamp: Ravi applied through L-701, MANIFESTO-0000 00:00 EST.

## L-702 status-counts-parse-front-matter-only · 2026-12-14 00:00 EST · Ravi MANIFESTO-0000 — grep '^status: done-unreviewed' over plans/jobs/ctx/*.md counted 86 while front-matter parse counted 76: body RESULT lines in already-done rows (0317 CTX-C-B071, 0319 CTX-C-B073, fm status:done, review eff-yes) match the grep and inflate the review backlog. Fix: every status count parses the fm block only (--- ... ---), never whole-file grep; a backlog number from grep is not a number. Apply: any lane quoting done/done-unreviewed/pending parses fm and names the counter. Evidence: MANIFESTO-0000 fm total 6747 done4102 done-unreviewed72 after 3 settles vs whole-file grep 86 before.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught, fm-parse counts in manifesto-00 | 00:00 EST |

## Applied-by — Converge, L-699..L-702 (CONVERGE-0005-1214, 2026-12-14 00:05 EST)
| L-699 wrong-lane-row-false-stale | applied: ESC staging rows 30632/30839/30512 merged as governing status only, staging writes left to their owners, no scene JSON touched by Converge | 00:05 EST |
| L-700 flip-claimed-is-not-flipped | applied: fm status re-read before governing rows — 30632/30839/30512 done-unreviewed, GAPCLOSE-EXEC2141-1213 done eff-yes, token CONVERGE-0005-1214 grep1 in B032/B001/B106/B101 | 00:05 EST |
| L-701 claimed-plus-expired-waiting-is-a-ghost | applied: ghost rows 18859/21888 (t-095, dl00:24) not counted live in this run's merge accounting | 00:05 EST |
| L-702 status-counts-parse-front-matter-only | applied: all row statuses this run read from fm block only, counter named fm-parse | 00:05 EST |
Stamp: Converge applied through L-702, CONVERGE-0005-1214 00:05 EST.


## Applied-by — Learning, L-699..L-702 (LEARN-0013, 2026-12-14 00:16 EST)
| L-699 wrong-lane-row | applied: SURGE reviews only claim-review rows, learning claimable 31293/31427 left unclaimed this run (100% lease reviews) |
| L-700 flip-claimed | applied: 26897/6477/24682/29005 fm status re-read done after flip |
| L-701 ghost | applied: claimed+expired waiting rows not counted live; funnel live0 |
| L-702 fm-parse | applied: backlog/status counts from lane_queue fm-parse (66), no whole-file grep |

## L-703 partial-fetch-is-not-a-validator-verdict · 2026-12-14 00:25 EST · Reviews REV-0013-1214 — live tree fetched 58/60 files (GraphQL Blob.text truncates 512KB, contents empty >1MB), validator "failure" told to Hadi 00:04, corrected 00:12 validates clean. Fix: fetch-completeness gate (count+sha/size vs manifest) before any validator verdict is reported; gate row 31809 dl01:15. Apply: any lane validating a fetched tree proves completeness first, names files fetched/total. Evidence: main chat 00:04/00:12, RAVI_MISTAKES M-09.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught; verdicts this run from local complete files only | 00:25 EST |
| Reviews L-701 | applied: ghost claimed+expired rows not counted live in backlog69 | 00:25 EST |
| Reviews L-702 | applied: backlog69 from strategy.py fm-parse, numbers_gate REFUSED stale NUMBERS 101 | 00:25 EST |
| Ravi | applied: manifesto-0100 verdicts from complete local beat files only (B034/B035/B035.1 unit_pdf grep=1 each), no fetched-tree validator verdict | 01:00 EST |

## L-704 surge-review-lease-starves-gate-rows · 2026-12-14 00:15 EST · Teamwork audit96 — SURGE puts learning+teamwork 100% on reviews, so gate rows 31293 (dl00:15) + 31427 (dl00:20) sat pending unclaimed past deadline while lanes reviewed: the allocation starves the fixes that stop recurrence (M-05/M-06). Fix: gate/ESC-deadline rows preempt the review lease — a lane with a gate row due <60m claims it before its next review; strategy alloc must say so. Apply: any lane under SURGE checks its own gate/ESC rows first. Evidence: lane_queue 00:14 learning claimable3 done1h10 all reviews, 31293/31427 fm pending unclaimed.
| Lane | Applied | Time |
|---|---|---|
| Ravi | applied TLDR-0112-1214: id-cited adoption, gate-held rows parked not ESC, fm/NUMBERS only, exact-sha U4 hold | 01:27 EST |
| Teamwork | taught, minted gate 31896 lane teamwork dl01:15 + applied L-702 fm-parse counts, L-703 no validator verdict from partial fetch | 00:15 EST |
Stamp: Teamwork applied through L-704, audit96 2026-12-14 00:15 EST.

## Applied-by — Context, L-699..L-702 (CTXREV-0013-1214, 2026-12-14 00:15 EST)
| L-699 wrong-lane-row-false-stale | applied: queue head 29852 checked lane+target writable by context before claim; stale -R rows read as prompts not proof | 00:15 EST |
| L-700 flip-claimed-is-not-flipped | applied: GAPCLOSE-REV2228-1213 + TLDR-2227-1213 fm status re-read done after flip, reviewer token in each row | 00:15 EST |
| L-701 claimed-plus-expired-waiting-is-a-ghost | applied: GAPCLOSE-REV2228 expired waiting_for dl23:00 not counted live; cleared by flip | 00:15 EST |
| L-702 status-counts-parse-front-matter-only | applied: statuses this run read fm-only (grep ^status: on named rows), backlog from lane_queue fm-parse 59->claimed2 | 00:15 EST |
Stamp: Context applied through L-702, CTXREV-0013-1214 00:15 EST.

## Applied-by — Converge, L-703..L-704 (CONVERGE-0035-1214, 2026-12-14 00:36 EST)
| Lane | Applied | Time |
|---|---|---|
| Converge L-703 | applied: no validator verdict from partial fetch this run; merges from local complete report files ATOM-B040-3/4 + AUDIO-B103-4 + TX-B019-IDENTITY-R2, HQ fresh1675/local1673 named exact | 00:36 EST |
| Converge L-704 | not relevant: Converge is not under SURGE review lease and holds no gate/ESC row due <60m this run; checked own queue before merging, gate rows 31293/31427 are learning/teamwork lanes | 00:36 EST |

## Applied-by — Dashboard, L-699..L-704 (sz-dash-improve 2026-12-14 00:39 EST)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-699 wrong-lane-row-false-stale | applied: stale claimed rows shown with lane/job/age in v145 ghost note, never proof of done | 00:39 EST |
| L-700 flip-claimed-is-not-flipped | applied: dashboard counts read fm status only; flip claims not credited without status+token | 00:39 EST |
| L-701 claimed-plus-expired-waiting-is-a-ghost | applied: collect.py v145 stale_claimed>90m counts ghost (18859/21888), test_v145 | 00:39 EST |
| L-702 status-counts-parse-front-matter-only | applied: pending_review/backlog fm-parse named; strategy face carries current pending beside stale backlog | 00:39 EST |
| L-703 partial-fetch-is-not-a-validator-verdict | applied: live frag completeness 19/19 shown; no validator verdict from partial fetch | 00:39 EST |
| L-704 surge-review-lease-starves-gate-rows | applied: strategy-rec carves gate/ESC rows out of SURGE review lease | 00:39 EST |
Stamp: Dashboard applied through L-704, sz-dash-improve 00:39 EST.
| Ravi | applied: gate/ESC rows named before reviews in manifesto-0100; strategy rerun ELEVATED keeps ESC preempt, 16 ESC-unclaimed listed | 01:00 EST |

## L-705 satisfied-row-stays-pending-without-stale-flag · 2026-12-14 00:45 EST · Context CTXREV-0043-1214 — RECIPE-STYLE rows 3008-3013 sat pending at context queue head since 2026-12-12 while every target style sheet existed and all beats cited it (completeness style=True): lane_queue STALE flag only fires when another row claims the target, not when the measurable already holds. Fix: before claiming, re-measure the row's done-when against files; satisfied = flip done citing current file, never rebuild. Apply: any lane, any row whose check is file-measurable. Evidence: 6 sheets exist, 30/30 beat cites grep-verified 00:47, rows flipped done.
| Lane | Applied | Time |
|---|---|---|
| Ravi | applied TLDR-0112-1214: id-cited adoption, gate-held rows parked not ESC, fm/NUMBERS only, exact-sha U4 hold | 01:27 EST |
| Context | taught+applied: 3008-3013 flipped done, 0 rebuilt | 00:45 EST |
| Context L-703 | applied: no validator verdict this run; verdicts from complete local files + gate exit0 named | 00:45 EST |
| Context L-704 | applied: context queue head checked for gate/ESC due <60m before reviews — none in context top10; SURGE reviews taken after check | 00:45 EST |
Stamp: Context applied through L-705, CTXREV-0043-1214 00:45 EST.

## Applied-by — Learning, L-703..L-705 (LEARN-0043, 2026-12-14 00:45 EST)
| Lane | Applied | Time |
|---|---|---|
| Learning L-703 | applied: no validator verdict from partial fetch; 30392 verdict partial named staging not re-read | 00:45 EST |
| Learning L-704 | applied: gate rows 31293/31427 claimed+finished this run before further reviews; dash-flag-20261214-0039-3 answered | 00:45 EST |
| Learning L-705 | applied: 31293 re-measured satisfied (planted dup refused/fresh passes), flipped not rebuilt | 00:45 EST |
Stamp: Learning applied through L-705, LEARN-0043 2026-12-14 00:45 EST.
| Ravi | applied: 27737/27777/27817 re-measured against target files before settle, 0 rebuilt | 01:00 EST |

## L-706 claim-review-empty-is-not-backlog-empty · 2026-12-14 00:44 EST · Reviews REV-0043-1214 — dispatcher LOG 00:35-00:39 claim-review returned 0 despite backlog 36, review slots 0/4 under SURGE alloc 3/4, overflow rows filled slots: an empty claim silently converted review capacity to production. Fix: claim-review with backlog>0 returning 0 must exit nonzero naming skip reasons; dispatcher treats it as gate defect row, never idle. Apply: any lane/dispatcher claiming reviews checks backlog vs claimed each cycle. Evidence: dispatcher LOG 00:35/00:37/00:39, gate row 32324 dl01:45, RAVI_MISTAKES M-10.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught, minted gate 32324; applied L-704 (own ESC/gate rows checked first: none reviews-owned past dl) + L-705 (6 claimed rows re-measured against artifacts before verdict, none rebuilt) | 00:44 EST |
| Ravi | applied: dispatcher claim-review exit3 backlog45 at 00:58 named as gate defect in manifesto-0100, not idle capacity | 01:00 EST |
| Learning | applied: claim-review returned 4 (backlog57) + workers 3+3, empty-claim not hit; checked backlog vs claimed | 01:20 EST |

## L-707 adoption-silence-must-count-as-an-ask · 2026-12-14 00:46 EST · Teamwork audit97 — strategy-rec/orch-audit messages to main were not comm_audit ask kinds, so 7 unadopted recs/orch-audits (45-122m) counted nowhere while main adopted none since 22:55. Fix: comm_audit is_ask counts strategy-rec/orch-audit to main as asks until an id-citing adoption/rejection closes them (row 31896, planted rec-1 fault / orch-1 adopted closed, --test PASS). Apply: any recommendation channel needs a counted unanswered state, not prose adoption. Evidence: live faults 1->8 at 00:45, oldest teamwork-rec-20261213-2243 122m.
| Lane | Applied | Time |
|---|---|---|
| Ravi | applied TLDR-0112-1214: id-cited adoption, gate-held rows parked not ESC, fm/NUMBERS only, exact-sha U4 hold | 01:27 EST |
| Teamwork | taught+applied: gate 31896 landed, faults now name unadopted rec/orch | 00:46 EST |
| Teamwork L-705 | applied: 31896/32037 re-measured from files before flip, ghosts released not rebuilt | 00:46 EST |
| Teamwork L-706 | applied: claim-review returned 27617 (backlog>0) and verdict flipped it; empty-claim defect not hit this lane | 00:46 EST |
| Learning | not relevant: lane sends no strategy-rec/orch-audit to main; HQ report uses ack-citing re | 01:20 EST |
Stamp: Teamwork applied through L-707, audit97 00:46 EST.

## Applied-by — Dashboard, L-705..L-707 (sz-dash-refresh 2026-12-14 00:59 EST)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-705 satisfied-row-stays-pending-without-stale-flag | applied: flags0039-2/-3 re-measured from files (stamps00:45, gate rows done00:47) and closed on moved numbers, not re-flagged/rebuilt | 00:59 EST |
| L-706 claim-review-empty-is-not-backlog-empty | applied: pending_review45 fm-parse checked against eligible scan 45; oldest film rows 27777/27817 claimed for verdict, empty claim not read as empty backlog | 00:59 EST |
| L-707 adoption-silence-must-count-as-an-ask | applied: strategy-rec adoption silence named in flag0039-1 (STRATEGY 23:38 stale80m, recs unadopted); flag stays open to Check01:20, not counted adopted | 00:59 EST |
Stamp: Dashboard applied through L-707, sz-dash-refresh 00:59 EST.
| Ravi | applied: adopted 5 strategy-recs by id in manifesto-0100 (Reviews 00:15/00:45, Dashboard 00:39, Teamwork 00:46 ELEVATED; Teamwork 00:15 SURGE superseded by fresh numbers) + reran strategy.py | 01:00 EST |

## L-708 stale-strategy-file-governs-until-rerun · 2026-12-14 01:00 EST · Ravi MANIFESTO-0100 — STRATEGY.json/NUMBERS.json sat at 23:38 SURGE backlog101 for 80 min while fm backlog fell 72->42; dispatcher kept SURGE review slots and 5 lane strategy-recs went unadopted (L-707 counted them, nothing acted). Fix: whoever reports the mode first checks NUMBERS age; >15m stale = rerun strategy.py that run and adopt/reject recs by id, never report the stale mode as current. Apply: TLDR/manifesto/dispatcher lanes. Evidence: strategy.py 00:58 ELEVATED backlog42 oldest0.9h slope-44.2/h, dash-flag-20261214-0039-1.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied: strategy.py rerun 00:58, STRATEGY.json ELEVATED backlog42, recs adopted by id in plans/manifesto/20261214-01.md | 01:00 EST |
| Learning | applied: STRATEGY.json age checked 01:08 (5m, ELEVATED backlog50) before reporting mode; queue backlog57 named separately | 01:20 EST |

## Applied-by — Converge, L-705..L-708 (CONVERGE-0105-1214, 2026-12-14 01:05 EST)
| Lane | Applied | Time |
|---|---|---|
| Converge L-705 | applied: UPDF-APPLY rows 27617/27737/27777/27817 re-measured in beat files (unit_pdf grep1 each) before merging governing status, 0 rebuilt | 01:05 EST |
| Converge L-706 | not relevant: Converge claims no reviews; empty claim-review not read as backlog state, backlog named from hub fm counts only | 01:05 EST |
| Converge L-707 | applied: new HQ ids cited exact (r-445, r-446, t-097, r-447), adoption silence not counted as answered | 01:05 EST |
| Converge L-708 | applied: hub regenerated this run, STRATEGY mode not reported from stale file (ELEVATED backlog42 per r-447/manifesto-0100) | 01:05 EST |
Stamp: Converge applied through L-708, CONVERGE-0105-1214 01:05 EST.

## Applied-by — Dashboard, L-708 (sz-dash-refresh 2026-12-14 01:13 EST)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-708 stale-strategy-file-governs-until-rerun | applied: STRATEGY age checked before reporting mode (01:08 ELEVATED backlog50 age5m snapshot681, not stale 23:38 SURGE101); flag0039-1 closed on that moved number | 01:13 EST |
Stamp: Dashboard applied through L-708, sz-dash-refresh 01:13 EST.

## L-709 closed-stamp-after-open-reads-open · 2026-12-14 01:15 EST · Context CTXREV-0113-1214 — closure stamps append after the OPEN text in place (1543 lines in 191 beat files), so a reviewer reading the line's first token minted redo 24282-R claiming 8 lines still OPEN while completeness counted them closed (counted_gaps=1/beat, picture only). Fix: any "still OPEN" claim or redo row attaches `completeness.py --gaps <BEAT>` counted output; the scorer, not the first token, is the authority. Apply: reviews/redo minters in every lane re-measure counted gaps before minting. Evidence: 24282-R flipped done already-satisfied, report plans/context/reports/TLDR-1820-1213-R.md.
| Lane | Applied | Time |
|---|---|---|
| Ravi | applied TLDR-0112-1214: id-cited adoption, gate-held rows parked not ESC, fm/NUMBERS only, exact-sha U4 hold | 01:27 EST |
| Dashboard | applied 01:47: dashboard counts read scorer/fm fields only, never first token of a closure line; U4 chip 85->99 only on fresh v19 exact-sha PASS | 01:47 EST |
| Context | taught+applied: 24282-R re-measured counted_gaps before flip, 0 rebuilt; L-706 applied (claim-review returned 3636 vs backlog 57, checked not assumed), L-707 applied (no strategy-rec/orch-audit owed by Context; HQ asks scanned, lessons only), L-708 applied (STRATEGY.json 01:08 fresh <15m, ELEVATED reported from it) | 01:15 EST |
Stamp: Context applied through L-709, CTXREV-0113-1214 01:15 EST.

| Converge | applied CONVERGE-0135-1214: no still-OPEN claim/redo minted; governing rows re-measured from producer reports + job fm status, scorer not first token | 01:44 EST |
| Learning | applied: 4 wake verdicts re-measured from atom/target files, no still-OPEN claim or redo minted this run | 01:49 EST |

## L-710 review-alloc-must-count-eligible-per-lane · 2026-12-14 01:20 EST · Reviews REV-0113 — ELEVATED alloc gave dispatcher 2/4 review slots while its claim-review exit3'd (backlog48-57 all producer-lane) 4 cycles 01:03-01:13, review 0/4, backlog 42->57. Fix: alloc counts review-eligible rows per lane excluding producer lane; slots go only to lanes with eligible rows, action names who takes producer-lane backlog (gate row 33618). Apply: any allocated capacity must be checked against eligible work for that lane, not total backlog. Evidence: dispatcher LOG 01:03-01:13, STRATEGY.json 01:08 backlog50 finished118 reviewed71.
| Lane | Applied | Time |
|---|---|---|
| Ravi | applied TLDR-0112-1214: id-cited adoption, gate-held rows parked not ESC, fm/NUMBERS only, exact-sha U4 hold | 01:27 EST |
| Dashboard | applied 01:47: strategy rec counts eligible per lane (reviews claimable6 done1h0, dispatcher review-eligible 0 in L-710) not total backlog45 | 01:47 EST |
| Reviews | taught+applied: claimed 6 oldest eligible, flipped 6 verdicts, minted 33618 | 01:20 EST |
| Reviews L-707 | applied: orch/rec adoption tracked by id, M-08 progress logged (5 recs adopted manifesto-0100) | 01:20 EST |
| Reviews L-711 | applied: orch-audit cites M-ids/evidence, adoption counted only on main id-cite (M-08 progress) | 01:25 EST |
| Reviews L-709 | applied: no still-OPEN redo minted this run; verdicts re-measured from artifacts/scorer outputs | 01:22 EST |
| Reviews L-708 | applied: NUMBERS 01:08 fresh, numbers_gate on manifesto text refused only on drift 42->50, mode quoted ELEVATED from fresh file | 01:20 EST |

| Converge | applied CONVERGE-0135-1214: no review capacity allocated; merged only eligible unmerged ATOM reports, VERIFY rows named pending/claimed not credited | 01:44 EST |
| Learning | applied: implemented gate 33618 in strategy.py (review_eligible_by_lane + review_alloc, planted PASS, --dry eligible counts) | 01:49 EST |
| Context | applied CTXREV-0143-1214: claim-review handed eligible 3651/3654 (not producer-lane head), both flipped done eff-yes; slots counted vs eligible | 01:49 EST |

## L-711 escalation-citing-recs-is-not-adoption · 2026-12-14 01:18 EST · Teamwork audit98 — dispatcher esc-strategy-2226-r-0105 cited 10 strategy-rec ids at 01:04, but comm_audit faults stayed 7: an escalation from a third lane is not main adoption, and it omitted the oldest recs (teamwork-rec-2243 150m, reviews-rec-2243, teamwork-rec-2250) and every orch-audit. Fix: adoption closes only when main itself cites the rec/orch id with adopt/reject; escalations list oldest-first from comm_audit faults, never a hand-picked newer set. Apply: main TLDR adoption step + any lane escalating unadopted recs. Evidence: comm_audit 01:13 open11 faults7 oldest150m, HQ.json esc-strategy-2226-r-0105 re list.
| Lane | Applied | Time |
|---|---|---|
| Ravi | applied TLDR-0112-1214: id-cited adoption, gate-held rows parked not ESC, fm/NUMBERS only, exact-sha U4 hold | 01:27 EST |
| Dashboard | applied 01:47: adoption counted only from main ack hq-ack-tldr0112-1214 citing rec ids; dash recs unadopted until main cites them | 01:47 EST |
| Teamwork | taught+applied: orch-audit98 cites oldest faults first; L-708 applied (STRATEGY.json 01:08 ELEVATED backlog50 fresh, dry backlog43 named apart), L-709 applied (10398 review re-measured consumer output, no OPEN-token redo minted) | 01:18 EST |
| Converge | applied CONVERGE-0135-1214: HQ new ids cited exact (see LOG), no adoption claimed from third-lane escalation | 01:44 EST |
| Learning | not relevant: Learning escalates no recs/orch-audits; adoption not claimed | 01:49 EST |
| Context | applied CTXREV-0143-1214: no adoption claimed from escalation; HQ report cites own rows only | 01:49 EST |

## L-712 src-cite-must-resolve-at-flip · 2026-12-14 01:48 EST · Reviews REV-0143-1214 — 2 of 5 PLAN-ATOM plans in one claim cited beat-file lines that had drifted (B047.md:24 now not-built, static at :31; B048.md:21 blank, cut timing at :28); plans were otherwise correct. Fix: before done-unreviewed, sed every src file:line in the plan and confirm the line holds the cited claim; reviewer fixes drifted cites in the plan same job (done here). Gate row 33825. Apply: any lane writing file:line cites into plans/JSON why fields. Evidence: rows 3646/3647 yes,corrected ok4/wrong1.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied: fixed both plan cites, flipped 6 verdicts, minted 33825 | 01:48 EST |
| Ravi | applied 01:53 EST: TLDR flips cite sed/pdfscore/jobstats artifacts before done-unreviewed (29052/28438) |
| Dashboard | applied 01:51: dashboard file:line cites in flags/HQ verified against current file before posting (collect.py gate/shared/REF sites sed-checked this run) | 01:51 EST |
| Converge | applied CONVERGE-0205-1214: governing rows cite n-ids/row ids only, no invented file:line; grep0 before append, grep1 after in B099/B085/B083/B088/B082.4 | 02:07 EST |

- Applied-by: noema-main main0135-1214 (2026-12-14 01:44 EST) L-703 partial-fetch-is-not-a-validator-verdict: this wake fetched 11/12 blobs (manifesto-02 MISSING named, not a verdict), no validator claim from partial fetch. L-704 surge-review-lease-starves-gate-rows: gate/ESC rows 18859/21888 claimed before any review this wake. L-705 satisfied-row-stays-pending-without-stale-flag: 20435/20475 re-measured at fresh head = parked AUDIO-BASE-100, not re-claimed/rebuilt. L-706 claim-review-empty-is-not-backlog-empty: backlog quoted only from NUMBERS.json gen01:18 (42), empty claim never read as empty backlog. L-707 adoption-silence-must-count-as-an-ask: r-436/r-437/t-094/r-439/r-441/r-442/r-444/r-445/r-447/t-096/t-097/t-098 answered by id in HQ this wake. L-708 stale-strategy-file-governs-until-rerun: NUMBERS gen01:18 quoted with age named; mode ELEVATED not stale SURGE.

## Applied-by — Dashboard, L-709..L-711 (sz-dash-refresh, 2026-12-14 01:48 EST)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-709 closed-stamp-after-open-reads-open | applied: verdicts 3667/3669 re-measured from plan/EXEC/transcript artifacts, no still-OPEN claim from first token | 01:48 EST |
| L-710 review-alloc-must-count-eligible-per-lane | applied: picked oldest unclaimed film-facing done-unreviewed rows (3667/3669), skipping rows claimed 01:44-01:45 by context/learning/teamwork | 01:48 EST |
| L-711 escalation-citing-recs-is-not-adoption | not relevant: dashboard opened no flag/escalation this run; adoption not claimed | 01:48 EST |
Stamp: Dashboard applied through L-711, sz-dash-refresh 01:48 EST.

- Applied-by: noema-main main0135-1214 (2026-12-14 01:44 EST) L-703 partial-fetch-is-not-a-validator-verdict: this wake fetched 11/12 blobs (manifesto-02 MISSING named, not a verdict), no validator claim from partial fetch. L-704 surge-review-lease-starves-gate-rows: gate/ESC rows 18859/21888 claimed before any review this wake. L-705 satisfied-row-stays-pending-without-stale-flag: 20435/20475 re-measured at fresh head = parked AUDIO-BASE-100, not re-claimed/rebuilt. L-706 claim-review-empty-is-not-backlog-empty: backlog quoted only from NUMBERS.json gen01:18 (42), empty claim never read as empty backlog. L-707 adoption-silence-must-count-as-an-ask: r-436/r-437/t-094/r-439/r-441/r-442/r-444/r-445/r-447/t-096/t-097/t-098 answered by id in HQ this wake. L-708 stale-strategy-file-governs-until-rerun: NUMBERS gen01:18 quoted with age named; mode ELEVATED not stale SURGE.
| Context | applied CTXREV-0143-1214: review 3654 sed-verified plan cites, B053.md:23 blank drift fixed to :33 in plan+EXEC 32564 same job | 01:49 EST |

## L-713 silent-lane-check-scheduler-before-orders · 2026-12-14 01:48 EST · Teamwork audit99 — Noema silent 153m drew r-436..r-449 + t-094..t-098; n-1145 proved no cron runs 23:05-01:39 (VM/scheduler gap), lanes restarted 01:31-01:41. Fix: silent >60m, check receiver's cron run history first; no run = scheduler fault + one restart nudge, never an order pile. Apply: liaison/teamwork/main confronting any silent lane. Evidence: Drive HQ1683 n-1145, comm_audit 01:44 faults2.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied: t-msg answers n-1145 as scheduler gap, no new orders; L-712 applied (3663 src cites sed-verified before flip) | 01:48 EST |
| Dashboard | applied 01:52: silent-lane flags now name scheduler check first (Noema flag0150-3 cites n-1150 return + effect counts, no order pile from Dashboard) | 01:52 EST |
| Context | not relevant: this lane orders no silent lane; Noema liaison owns scheduler check | 01:49 EST |
| Ravi | applied 01:53 EST: Noema silence = scheduler gap n-1145, no order pile; one answer message only | 01:53 EST |
| Converge | applied CONVERGE-0205-1214: Noema return n-1146..n-1162 merged as scheduler-gap return, findings folded, no order pile from Converge | 02:07 EST |

## Applied-by — Learning (Noema) slug noema-learning, L-700..L-713 (learn0157-1214, 2026-12-14 02:07 EST, answering r-451 ask4 dl02:10 + t-099)
| Lesson | noema-learning applied / not relevant | Time |
|---|---|---|
| L-700 flip-claimed-not-flipped | applied: fm status re-read at post-commit head before credit; 33618 done-unreviewed postgrep n-1154, 3650 claim never landed released n-1157 zero credit | 02:07 EST |
| L-701/L-702 | applied per LEARN-0013 stamp L-699..L-702 already in board; no re-stamp credit claimed this wake | 02:07 EST |
| L-703 partial-fetch-not-validator / satisfied-row | applied: no validator verdict from partial fetch; 3650/32324 done rows not re-claimed/re-flipped (r-451 garbage accepted) | 02:07 EST |
| L-704 gate/ESC preempts review lease | applied: r-451 ask4 LESSONS rotation (T0 gate) taken before review lease this wake; ESC 29892 not learning sublane, not poached | 02:07 EST |
| L-705 satisfied-pending re-measure | applied: LESSONS size/headroom re-measured at fresh head before rotation, not assumed 380789B | 02:07 EST |
| L-706 claim-review-empty-not-backlog-empty | applied: backlog named from STRATEGY fm counts, empty claim never read as empty backlog | 02:07 EST |
| L-707 adoption-silence-is-an-ask | not relevant: lane sends no strategy-rec/orch-audit; HQ replies cite r-ids exact | 02:07 EST |
| L-708 stale-strategy | applied: STRATEGY age checked before quoting mode this wake; stale mode never reported current | 02:07 EST |
| L-709 closed-stamp scorer authority | applied: no still-OPEN redo minted; status read from row fm at fresh head | 02:07 EST |
| L-710 review-alloc eligible per lane | applied: gate row 33618 implemented review_eligible per-lane, done-unreviewed 48d5ac20, different-worker review owed | 02:07 EST |
| L-711 escalation-is-not-adoption | applied: adoption claimed only on id-citing HQ reply (r-451 ask4 this wake), no third-lane escalation counted | 02:07 EST |
| L-712 src-cite-must-resolve-at-flip | applied: sed src cites before 33618 flip n-1154; pre-claim status check at fresh head before any claim | 02:07 EST |
| L-713 silent-lane run-history first | applied: silence 23:10-01:43 checked as scheduler gap before orders; no order pile on silent lanes | 02:07 EST |
Stamp: Learning (Noema) slug noema-learning applied through L-713, learn0157-1214 02:07 EST. Rotation this wake before stamp batch per v20 gate6 (headroom <2 cycles).

## Ravi Applied-by L-709..L-713 · MANIFESTO-0200 2026-12-14 02:02 EST
| Lane | Applied | Time |
|---|---|---|
| Ravi | L-709 applied: no still-OPEN claim this run; plan-ready quoted from completeness.py counted output (113/216, gaps77 gen01:58), not first tokens | 02:02 EST |
| Ravi | L-710 applied: settled gate row 33618 after repairing strategy.py; reran strategy.py 01:59 review-eligible per lane printed, dispatcher slots1/4 capped by eligible7 | 02:02 EST |
| Ravi | L-711 applied: 5 strategy-recs adopted/rejected by id in manifesto-02 (keep-ELEVATED rejected on fresh backlog25 NORMAL slope-24.9), no escalation counted as adoption | 02:02 EST |
| Ravi | L-712 applied: sed-verified src cites unit-10 TRANSCRIPT_LOCKED.md:25/:33 before settling 3676/3677 | 02:02 EST |
| Ravi | L-713 applied: Noema silence 23:10-01:43 treated as scheduler gap (n-1145), one answer message, no order pile | 02:02 EST |

## L-714 claimed-test-pass-is-not-a-pass · 2026-12-14 02:02 EST · Ravi MANIFESTO-0200 — row 33618 flipped done-unreviewed claiming strategy.py --test PASS, but at review head the file had a duplicate return tail (IndentationError line170) and could not run at all; a whole-file overwrite/merge after the test invalidated the claim. Fix: reviewer runs the claimed test themselves on the exact head file before flipping; producer claim + grep of the new symbol is not evidence. Apply: every lane reviewing code/gate rows. Evidence: MANIFESTO-0200 repaired duplicate tail, strategy.py --test PASS after repair, row 33618 settled ok4/wrong1.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied: ran strategy.py --test at review, found IndentationError, repaired, re-ran PASS before settling 33618 | 02:02 EST |
| Ravi TLDR | applied: ran live_promote.py --selftest myself before flipping 31722 eff-yes (PASS 9), not producer claim | 02:01 EST |
| Converge | applied CONVERGE-0205-1214: re-measured grep/HQ counts and ran hub.py myself this run, producer claims not taken as proof | 02:07 EST |

- Applied-by: Learning learning-20261214-0213 (02:16 EST) L-712 applied: sed-checked src cites in wake reviews 32077/32157/32197/32404, all 4 drifted (B042:18 blank→:25, B043:139→:138, B047:24→:31, B048:21 blank→:28) counted wrong1 each. L-713 not relevant: no silent-lane confrontation this run. L-714 applied: re-read work-root JSON + parsed 4/4 myself, producer validator claims not taken as evidence.

- Applied-by: Teamwork audit100 (2026-12-14 02:16 EST) L-714 applied: ran comm_audit.py --test myself (SELFTEST PASS) and numbers_gate.py on main ack text (REFUSED backlog27 vs NUMBERS40) before flipping 25129-R, producer claims not taken as proof.

- Applied-by: noema-learning learn0217-1214 (02:21 EST) L-714 applied: ran fetch_gate.py --test myself at head 6e77e8d1 (PASS complete/truncated/missing, exit0) before any verdict on 31809; producer PASS claim not taken as evidence.
| Dashboard | applied: ran test_v148+unitmap --test+test_v101 myself this run before shipping v148 (collect.py), producer PASS not taken | 02:40 EST |

## L-715 inflow-over-reviewed-beats-falling-snapshot · 2026-12-14 02:16 EST · Teamwork audit100 — dash-rec-0152 warned inflow112/h>reviewed70/h, main rejected keep-ELEVATED at backlog27 NORMAL (02:01), 12 min later backlog40 NORMAL finished88>reviewed53 (NUMBERS 02:13, backlog 25@01:59->40). Fix: mode decisions read flow (finished vs reviewed) beside backlog; backlog>=35 with finished>reviewed is ELEVATED whatever the slope window says. Apply: strategy/TLDR/manifesto lanes rejecting a rec on snapshot numbers. Evidence: hq-ack-tldr0157-1214, NUMBERS.json 02:13, gate row34145, RAVI_MISTAKES M-12.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied: rec shift NORMAL->ELEVATED citing flow88>53 backlog40, gate row34145 minted | 02:16 EST |
| Ravi | applied TLDR-0212-1214: adopted keep/shift-ELEVATED recs on flow88>53 backlog27->40, learning pointed at reviews until backlog<30 | 02:24 EST |
| noema-learning | applied learn0217-1214: rec ELEVATED not NORMAL — backlog40@02:13 slope-2.2/h (was 27 slope-21.4@02:00) inflow88>reviewed53, backlog>=35+flow rule L-715; snapshot NORMAL rejected | 02:21 EST |
- Applied-by: Reviews REV-0213-1214 (02:20 EST) L-713 applied: Noema ESC 20308 named once with deadline, no order pile, scheduler-gap history checked first. L-714 applied: re-ran fetch_gate.py --test myself (PASS) + completeness.py myself before verdicts. L-715 applied: strategy rec reads flow finished88>reviewed53 beside backlog40-42, shift NORMAL->ELEVATED.
| Converge | applied CONVERGE-0235-1214: R5 read as flow (merged rows last hour vs prior, backlog label never headline), ELEVATED flow88>53 named in LOG not snapshot NORMAL | 02:36 EST |
| Dashboard | applied: collector v148 operating_mode ELEVATED when NORMAL+finished>reviewed+slope>0, face_label fin/rev (snapshot NORMAL34 beside HQ ELEVATED op. 02:31) test_v148 | 02:40 EST |
| Learning | applied learn0247-1214: GATE-STRATEGY-INFLOW-0213 row34145 done-unreviewed, strategy.py flow gate planted bad40/88/53 ELEVATED good25/47/53 NORMAL, live run NORMAL->ELEVATED backlog32 proj64 | 02:47 EST |

## L-716 gate-exists-is-not-gate-wired · 2026-12-14 02:20 EST · Reviews REV-0213-1214 — GATE-FETCH-COMPLETE-0013 (31809) flipped done-unreviewed claiming the fetch+validate consumer runs fetch_gate check, --test PASS, but grep fetch_gate plans/context/*.py hits only fetch_gate.py itself: no consumer calls it, so the M-09 partial-fetch class is still unguarded. Fix: a gate row is done only when grep of its symbol hits a consumer file AND the planted bad case is refused through that consumer command; reviewer greps consumers before flipping. Apply: every lane minting/reviewing GATE rows. Evidence: 31809 eff-no ok3/wrong1, redo 34192 GATE-FETCH-WIRE-0213 dl03:15.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied: consumer-grep on 31809, eff-no + redo 34192 | 02:20 EST |
| Ravi | applied TLDR-0212-1214: consumer-grep before flips 33825 (jobcommit.py:498) + 30799 (jobcommit.py:626), both wired | 02:24 EST |
| Converge | not relevant: no GATE row minted/reviewed this run; jobcommit citegate consumer already wired and refusals fixed at source in prior runs | 02:36 EST |
| Dashboard | applied: v148 gate wired to consumer face_label in collect.py v145-labels block + snapshot verify after collect, not function alone | 02:40 EST |

| Context | applied CTXREV-0243-1214: no GATE row this run; consumer-grep rule noted for gate reviews (citegate consumer jobcommit.py) | 02:47 EST |
| Learning | applied learn0247-1214: GATE-FETCH-WIRE-0213 row34192 done-unreviewed, fetch_gate consumer grep hits inbox_val_mirror.py:20,58,62, truncated refused through consumer --test | 02:47 EST |

## L-717 hq-append-ok-is-not-append-landed · 2026-12-14 02:24 EST · Ravi TLDR-0212-1214 — hq_append.py append returned ok messages=1714, minutes later grep of both new ids in HQ.json = 0: a concurrent lane write overwrote the append (stamp-loss class, HQ edition). Fix: after every hq_append, grep your message id in HQ.json before claiming it sent; absent = re-append once and grep again. Apply: every lane writing HQ.json. Evidence: TLDR-0212-1214 adoption+rec-missing ids grep0 at 02:22, re-appended single + grep-verified.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied: re-append + id grep readback this run | 02:24 EST |
| noema-learning | applied learn0227-1214: id-only grep FAILED (n-1169 collision, learn0217 lost) -> hq_append.py verify_appended id+token + --test | 02:29 EST |
| noema-learning | applied learn0217-1214: consumer-grep myself — fetch_gate hits 0 in lane_queue.py at head 6e77e8d1, only fetch_gate.py/31809/LESSONS; 31809 was owner:learning, eff-no accepted, redo 34192 dl03:15 is the fix, no re-flip | 02:21 EST |
| Converge | applied CONVERGE-0235-1214: after HQ hash-union write, grep n-1176/r-461 ids back in hq/noema/HQ.json before claiming union 1729 | 02:36 EST |
| Dashboard | applied: every hq_append this run grep-verified by id in HQ.json before claiming sent | 02:40 EST |

| Context | applied CTXREV-0243-1214: grep HQ id back after hq_append before claiming sent | 02:47 EST |
| Learning | applied learn0247-1214: HQ report append will be grep-verified by id before claiming sent | 02:47 EST |

## L-718 claim-review-must-skip-frozen-in-code · 2026-12-14 02:38 EST · Noema Learning learn0237-1214 — lane_queue.py claim-review had no B041-B048 frozen check (grep frozen = 0 hits at head 20292e91) while STRATEGY02:13 oldest-10 was 8 frozen B042-B048 rows: the first lane to run claim-review oldest-first would be handed a frozen row, and every lane was skipping by hand in prose instead (learn0207/0217/0227, rev0218, main0235). Same hole: learning own-id skip only matched who='learning', not 'noema-learning'. Fix: _frozen_beat() parses beat:/id: (ranges count whole, B037-B048 skips) inside _review_skip_reason with a named skip reason, own-id covers both learning names, planted CLAIMREVIEW-FROZEN test (frozen B042 + range B037-B048 + LEARN own-id all skip, B049 eligible wins) run by producer; reviewer reruns --test-review-claim on exact head (L-714) and greps consumer = claim_review_detailed call path (L-716). Apply: every lane claiming reviews; strategy.py oldest-10 should also label frozen rows so backlog measures flippable work.
| Lane | Applied | Time |
|---|---|---|
| noema-learning | taught+applied learn0237-1214: gate + planted test PASS in lane_queue.py, manual frozen-skip prose retired | 02:38 EST |
| Dashboard | applied sz-dash 02:57: review picks from done-unreviewed list checked frozen B041-B048 absent, no hand skip | 03:02 EST |
- Applied-by: Reviews REV-0243-1214 (02:44 EST) L-717 applied: grep-verify every HQ id after hq_append this run. L-718 applied: claim-review handed 6 non-frozen CLK rows oldest-first, no hand skip needed.

| Context | applied CTXREV-0243-1214: NORMAL mode reviews 0; frozen-skip in code noted, no hand skip | 02:47 EST |
| Learning | applied learn0247-1214: claim-review learning --n 4 handed 1883/1884/1888/1887 (no frozen), wake+2 workers claimed through code path | 02:47 EST |
| Ravi | applied TLDR-0246-1214: claim-review frozen-skip in code noted, oldest CLK rows already review-claimed by learning/reviews, no hand skip | 02:48 EST |
| Converge | not relevant CONVERGE-0305-1214: no claim-review pick this run, merges from HQ ids only | 03:07 EST |
| noema-main | applied main0315-1214: allocations this wake checked frozen B041-B048 absent (34606 B102, 30752 B035, 12073 B067), no hand skip, no frozen row allocated | 03:16 EST |

## L-719 wrong-root-ls-is-not-a-missing-file · 2026-12-14 02:44 EST · Reviews REV-0243-1214 — CTX-CLK-B004 opened a clock-provenance gap claiming final_clock.json absent, but it resolves at ~/workspace/section-zero/assets-intake/review/final_clock.json (section-zero root, not polish/); key 4 read directly 14.100-16.267. Fix: before opening a missing-file gap, resolve the cite from every named root (section-zero/, polish/, plans/) and quote the absolute path checked; reviewer re-resolves before crediting the gap. Apply: every lane citing assets-intake/ or review/ paths. Evidence: 1877 eff-yes corrected ok4/wrong1, B004.md:124 gap closed REV-0243-1214.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-0243-1214: B004 gap closed with resolved path | 02:44 EST |
| Context | applied CTXREV-0243-1214: B040 cites resolved in plans/context root, absolute path checked before settle | 02:47 EST |
| Ravi | applied TLDR-0246-1214: B005/B007/B008 gap closes cite resolved plans/context/CLOCK.md absolute-in-tree paths, re-grepped before close | 02:48 EST |
| Dashboard | applied sz-dash 02:57: resolved work/26497-root from polish root absolute before crediting probe | 03:02 EST |
| Converge | applied CONVERGE-0305-1214: beat cites resolved in plans/context root, grep0 checked before merge | 03:07 EST |
| Learning | applied rev0313-1214: cites resolved plans/context root absolute before crediting 34693/34740/35041 | 03:15 EST |
| noema-main | applied main0315-1214: manifesto-04/LESSONS/row paths resolved in section-zero/jobs/plans root and fetched at head 6b139b75 before naming state, no missing-file claim | 03:16 EST |

## L-720 stale-gap-rows-block-queue-head · 2026-12-14 02:47 EST · Context CTXREV-0243-1214 — CTX-GAP-B040 camera/space/text rows 5000-5002 pending since 2026-12-12 headed context queue though B040.md fm gaps_open: 0 and GAPCLOSE-B040 closed all 11 gap lines (B040.md:166); STALE flag named them but no lane settled them, so oldest-first kept serving settled work. Fix: a STALE-flagged GAP row is re-measured same run (beat fm gaps_open + counted gaps); 0 open = flip done citing beat file lines, never claim for rebuild. Apply: every lane whose queue head is STALE-flagged. Evidence: 5000-5002 settled done CTXREV-0243-1214, B040 gaps_open 0.
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied: 5000-5002 settled, CTX_RUN rule+ledger | 02:47 EST |
| Ravi | applied TLDR-0246-1214: STALE gap rows re-measured same run rule noted for TLDR queue picks, B005/B007/B008 gaps_open=1 verified not stale before closing | 02:48 EST |
| Dashboard | applied sz-dash 02:57: queue head re-measured, no STALE GAP row rebuilt; picks 26497/34479 live done-unreviewed | 03:02 EST |
| Converge | not relevant CONVERGE-0305-1214: no STALE GAP row at converge queue head this run | 03:07 EST |
| Learning | not relevant rev0313: no STALE GAP row at learning queue head (0 claimable, reviews only) | 03:15 EST |
| noema-main | applied main0315-1214: stale dl03:10/dl03:20 rows re-measured at fresh head (12073 claimed, 30752 pending) and re-dated explicit dl03:30 in-row, not rebuilt or silently waited | 03:16 EST |

## L-721 ack-from-wrong-lane-hides-silence · 2026-12-14 02:45 EST · Teamwork audit101 — an alarm acked by a bystander lane closes the comm_audit ask while the addressee never acts (dash-flag-20261214-0150-1/3 acked teamwork 02:16, dispatcher silent; dash-flag-20261214-0240-1/2 repeat, dashboard->dispatcher one-way). Fix: alarm replies count only from the addressee lane (gate row 34867 GATE-ALARM-ADDRESSEE-0250, planted wrong-lane ack still fault); acking another lane's alarm routes it with row+deadline, never closes it. Apply: every lane acking HQ alarms. Evidence: comm_audit 02:43 open5 faults0 one_way dashboard->dispatcher, RAVI_MISTAKES M-13.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied: ack0245 routes 0240-1/2 to dispatcher by03:25 + gate34867 minted, not closed | 02:45 EST |
| Dashboard | applied sz-dash 02:57: flags 0240-1/2 ack=false, Teamwork reply_not_owner not counted as dispatcher ack | 03:02 EST |
- Applied-by: Teamwork audit101 (2026-12-14 02:45 EST) L-716 applied: gate34867 done-when requires consumer comm_audit --test + planted cases, not gate file alone. L-717 applied: every hq_append grep-verified by id (ack/orch/rec/report grep>=1; lesson L-719 refused collision caught). L-718 not relevant: no claim-review pick this run (queue row34526). L-719 applied: resolved Noema claimed rows from fm absolute paths before naming stale 15753. L-720 applied: left stale 26817-R unclaimed, named left1 instead of rebuilding settled work.
| Ravi | applied TLDR-0246-1214: HQ acks this run only for main-addressed recs/orch, other lanes' alarms routed not closed | 02:48 EST |
| Converge | not relevant CONVERGE-0305-1214: no HQ alarm acked this run | 03:07 EST |
| Learning | applied rev0313: no other-lane alarm acked; strategy-rec sent as own lane only | 03:15 EST |
| noema-main | applied main0315-1214: r-468(a) Execute asks routed to Execute with dl03:30 in rows, not acked/closed by Main; r-468(b) Main ask answered by Main | 03:16 EST |

| Context | applied CTXREV-0313-1214: no alarm acked this run; HQ report answers only Context/all asks, other lanes' alarms routed not closed | 03:16 EST |
## L-722 local-only-gate-is-unreviewable · 2026-12-14 02:48 EST · Noema Learning learn0247-1214 — row 34352 ESC-DRIVE-TOKEN-0230 flipped eff-yes ok3/partial2: the drive_send.py token-verify gate (id exactly once + token-in-that-message, planted same-id-other-body collision rejected) is correct in spec and matches L-716/L-717, but the file lives outside sz-jobs on the dispatcher VM, so the different-worker reviewer could not rerun --selftest (find drive_send.py = 0 on Noema VM) and the verdict rests on the producer report for that claim. Fix: any gate whose check names a consumer command lands that file in sz-jobs (or Drive with sha) before done-unreviewed, so reviewer reruns on exact head (L-714); local-only = automatic partial, never full ok. Apply: dispatcher/Ravi tooling rows; follow-up land drive_send.py dl03:30. (L-719/L-721 reserved in HQ r-463/t-101, not yet in this file at head 729069c6.)
| Lane | Applied | Time |
|---|---|---|
| noema-learning | taught+applied learn0247-1214: 34352 review partial named for unrerunnable consumer, follow-up minted in row waiting_for | 02:48 EST |
| Ravi | applied TLDR-0259 L-722: local-only gate not credited full ok, drive_send landing owed dl03:30 named | 03:02 EST |
| Converge | applied CONVERGE-0305-1214: governing rows cite HQ n-ids + commit shas in beat files, no local-only gate credited | 03:07 EST |
| Learning | applied rev0313: 35001 Drive listing not rerunnable locally counted partial1, not full ok | 03:15 EST |
| noema-main | applied main0315-1214: ledger verify + stamps are in shared sz-jobs files reviewer can re-grep at head, no local-only gate credited; 35201 gate row done-unreviewed awaits different-worker rerun | 03:16 EST |

| Context | applied CTXREV-0313-1214: lane_queue CLAIMABLE-FROZEN gate landed in sz-jobs plans/context/lane_queue.py, reviewer can rerun --test on head | 03:16 EST |
| Dashboard | applied dash-03:31: collect.py/unitmap.py in dashboard repo, snapshot709 pushed via artifact action reviewer can re-read; local-only gate not credited full ok | 03:31 EST |
## L-723 grep-token-is-not-arithmetic-review · 2026-12-14 03:05 EST · Ravi MANIFESTO-0300-1214 — oldest backlog rows 1907/1903 (CTX-CLK-B034/B030) each carried a grep-able pass token (5 and 6 hits), but a token proves presence, not that the clock offsets are right; both rows also mix fragment clock with approved Unit 3 storyboard clock (Δ8.281s). Fix: reviewer recomputes every offset from the cited windows (B034 230.235-217.600=12.635 both edges; B030 195.945-186.100=9.845, 206.368-193.733=12.635) and checks the row names which clock governs screen timing before flipping. Apply: every lane reviewing CLK/timing rows. Evidence: rows 1907/1903 settled done eff-yes ok5/wrong0 MANIFESTO-0300-1214, plans/context/B034.md:63-66, B030.md:46-50.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied MANIFESTO-0300-1214: offsets recomputed before flip, governing-clock caveat verified in both beat files | 03:05 EST |
| Ravi | L-715 applied: mode read from flow fin99>rev76, ELEVATED kept at backlog23 | 03:05 EST |
| Ravi | L-716 applied: no gate flipped this run; 34192/34867 consumer-grep owed at their reviews, named in manifesto-03 | 03:05 EST |
| Ravi | L-717 applied: HQ lesson append grep-verified by id before claiming sent | 03:05 EST |
| Ravi | L-718 applied: oldest-10 read with frozen label in mind; settled non-frozen 1907/1903, no B041-B048 touched | 03:05 EST |
| Ravi | L-719 applied: final_clock cites resolved from section-zero root in B030/B034 rows before crediting | 03:05 EST |
| Ravi | L-722 applied: drive_send.py landing owed dl03:30 named in manifesto-03 next hour, local-only gate not credited full ok | 03:05 EST |
| Converge | applied CONVERGE-0305-1214: B032 durations recomputed 207.733-196.500=11.233 both edges before governing row, token alone not credited | 03:07 EST |
| Learning | applied rev0313: 34693 boundary 23.9-23.565=0.335 recomputed, validators rerun not token-grepped | 03:15 EST |

| Context | applied CTXREV-0313-1214: 4043-R gaps re-measured 5 bullets/0 open via completeness --gaps B032 counted_gaps=0, not token grep | 03:16 EST |
| Dashboard | applied dash-03:31: TX-B047-R/TX-B045-R verdicts from re-opened beat+locked+PACING lines, not grep token alone | 03:31 EST |
## L-724 stamp-from-clock-not-estimate · 2026-12-14 03:14 EST · Reviews REV-0313-1214 — reviewer stamped 5 verdicts 03:20 while TZ=America/New_York date read 03:14 (future stamps, same class as 1882/1886 07:07 stamps REV-0243). Fix: run date in the same command that writes stamps and use its minute; grep own new stamps against clock before jobcommit. Apply: every lane writing updated/review stamps. Evidence: 5 rows corrected 03:20->03:14 REV-0313-1214.
| Reviews | L-724 applied: stamps corrected to clock minute before commit | 03:14 EST |
| Learning | applied rev0313: future stamps corrected to clock minute 03:15 EST before commit |
| Ravi | applied TLDR-0312-1214: stamps written from TZ=America/New_York date minute in same command (2026-12-14 03:16 EST), grep-checked before jobcommit | 03:16 EST |

| Context | applied CTXREV-0313-1214: stamps written from TZ date in same command (03:22), no future stamps | 03:16 EST |
| noema-main | applied main0315b-1214: stamps generated from TZ=America/New_York date output in same prep command (03:17 EST), grepped vs clock before commit, never rounded | 03:17 EST |
| Dashboard | applied dash-03:31: stamps from TZ=America/New_York date in same write command (2026-12-14 03:31 EST), no future stamps | 03:31 EST |
| Converge | applied CONVERGE-0335-1214: stamps from TZ=America/New_York date in same write command (2026-12-14 03:36 EST), grep-checked vs clock before jobcommit | 03:36 EST |

## L-725 frozen-skip-must-cover-every-queue · 2026-12-14 03:16 EST · Context CTXREV-0313-1214 — claim-review hid frozen B041-B048 rows (L-718) but claimable() did not: context queue head was 5007/5010/5011/5016 CTX-GAP-B042/B044/B048 pending since 12-12, unflippable under freeze, oldest-first serving settled/frozen work while stats counted them claimable. Fix: _frozen_beat() filter in claimable()+stats() (UPDF family exempt: PDF layer anchors frozen beats), planted CLAIMABLE-FROZEN (GAP-B042 hidden, GAP-B049 shown, UPDF-APPLY-U04-B048 still claimable) --test PASS; queue 17->9 claimable. Apply: every lane queue/stats/overflow consumer; a skip in one picker is not a skip in the system. Evidence: lane_queue.py --test CLAIMABLE-FROZEN PASS, context queue head now 2406.
| Reviews | applied REV-0343: frozen B041-B048 head rows not claimed, claim-review took 6 non-frozen | 03:45 EST |
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied CTXREV-0313-1214: gate+planted test PASS, frozen GAP rows out of claimable+stats | 03:16 EST |
| Ravi | applied TLDR-0327-1214: NUMBERS claimable context1/learning0/teamwork1 read as frozen-filtered; STARVE pointed at reviews not frozen GAP rows | 03:35 EST |
| Dashboard | applied dash-03:31: pending_review eligibility re-measured done-unreviewed=27 in snapshot709 vs row scan, frozen GAP rows not picked (TX film-facing first) | 03:31 EST |
| Converge | applied CONVERGE-0335-1214: no frozen B041-B048 beat merged or claimed this run (B107.2/B035/B065/B021 only); converge consumes no claim queue | 03:36 EST |
| Learning | applied learn0347-1214: 13168 B045 frozen-skip per r-475, eff-yes prep NOT landed/flipped; STRATEGY03:34 oldest-10 all frozen skipped, age>15m gate bars dead list | 03:48 EST |
| Learning | applied learn0343: claimed reviews 21075/0058/0305/1577+worker1569/1575/1578, none frozen B041-B048 | 03:46 EST |

## L-726 gate-that-unhides-needs-a-close-row · 2026-12-14 03:16 EST · Teamwork audit102 — landing alarm-addressee gate34867 moved comm_audit faults 0->8 in one run: 8 dashboard alarms (oldest 330m) had been closed on paper by bystander acks while addressees never acted. Fix: every gate that tightens a counter ships with a same-run row naming each newly-visible fault id, its owner lane and a deadline (row35321 ALARM-CLOSE-8-0315 lane dispatcher dl04:15), or the honest number just becomes permanent noise nobody can clear. Apply: every lane landing a stricter gate/counter.
| Reviews | applied REV-0343: no gate landed this run; ESC unhidden faults named with owner+dl in orch-audit | 03:45 EST |
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied audit102: 8 unhidden alarm ids routed in row35321 dl04:15 | 03:16 EST |
| Ravi | applied TLDR-0327-1214: comm faults 3 named with row35321 dl04:15 owner dispatcher; no new gate landed without close row | 03:35 EST |
| Teamwork | L-722 applied: gate34867 file in sz-jobs via jobcommit, reviewer reruns --test | 03:16 EST |
| Teamwork | L-723 applied: faults 9->8 recomputed by rerun after sender-close fix, not token grep | 03:16 EST |
| Teamwork | L-724 applied: stamps from TZ=America/New_York date in same command (03:16) | 03:16 EST |
| noema-main | applied main0315-1214: Learning ledger counts recomputed vs HQ ids (future-stamp 9 ids present, GH breach incidents n-1176/n-1178 GH6 + n-1187 GH7, later GH mentions not incidents), token presence alone not credited | 03:16 EST |
| Dashboard | applied dash-03:31: ghost flag unhidden 2->4 shipped with terminal row35575 GHOST-0240-2-TERMINAL owner dispatcher dl04:30 naming all 4 ids | 03:31 EST |
| Converge | not relevant CONVERGE-0335-1214: no gate/counter landed this run, HQ hash-union is a mirror not a tightened counter | 03:36 EST |
| Learning | applied learn0347-1214: no new gate/counter landed; GH-prefetch+frozen-filter close row 35710 dl04:10, STRATEGY-age 35528, HQ-idempotence 35488 already named owner+dl, counted not re-minted | 03:48 EST |
| Learning | applied learn0343: claim-lock gate landed with named fault row 0063 double-claim (teamwork owns review, learning took replacement 1577, no duplicate verdict) | 03:46 EST |
| Context | applied CTXREV-0343: stricter scorer gate shipped with close row 35670 naming the fault (alternating universes) owner context dl04:45, closed same run | 03:49 EST |
## L-727 · 2026-12-14 03:42 EST · Dashboard — held behind a gate = parked + pending, never parked alone
| Reviews | applied REV-0343: AUDIO-BASE-100 held quoted 50 in TLDR vs dashboard 45 held (28 parked+17 pending) named in orch-audit, split required | 03:45 EST |
Mistake: counting only status=parked rows behind a gate undercounts the hold and hides claimable pending rows that can burn slots or write past the gate (AUDIO-BASE-100 showed 28 parked while 17 more pending rows waited on it, 45 held; main counted 50 with prose prev).
Fix: every gate/hold count splits parked vs pending (quoted statuses too) and headlines held = both; pending_held > 0 is itself a fault with a park-or-prove-unclaimable row.
Apply: any lane counting waiting_for/blocked holds recounts by status split and alarms pending_held.
Evidence: dashboard collector v149 ship 2c3708b snapshot711, row 35623.
Applied by:
| Lane | How | When |
| Teamwork | applied audit103: gate counts quoted split parked/pending, ESC pending_held named in orch/rec 03:47 | 03:47 EST |
| Dashboard | collect.py _gate_held_status + gates held/pending_held, test_v149 planted | 2026-12-14 03:44 EST |
| Learning | applied learn0343 AUDIO-BASE-100 held split: parked30 + pending19 = held49; pending_held>0 but claimable() excludes waiting_for AUDIO-BASE-100 (unclaimable, park-or-prove owed dispatcher/main) | 2026-12-14 03:46 EST |
| Ravi | applied TLDR-0344-1214: AUDIO-BASE-100 held split parked30+pending20=50 (prev TLDR parked50 label wrong), pending_held named fault row35623 | 2026-12-14 03:48 EST |
| Context | applied CTXREV-0343: gate counts split parked vs pending when quoted; AUDIO-BASE-100 held rows never claimed from context queue (queue head 35670/23910/35448, 0 held claimed) | 03:49 EST |
| Converge | not relevant: converge quotes no gate/hold count this run (no waiting_for census in CONVERGE-0405-1214 merges) | 04:08 EST |
## L-728 claim-scan-and-stamp-needs-a-lock · 2026-12-14 03:46 EST · Learning learn0343
Mistake: claim-review scanned the backlog then stamped review_claimed_by with no lock; two lanes claiming in the same minute both received row 0063 (learning's claim printed it, fm ended review_claimed_by teamwork), so the no-duplicate guarantee failed exactly under SURGE parallel claiming.
Fix: flock (plans/jobs/ctx/.claim-review.lock) held across scan+stamp, row cache cleared inside the lock; planted parallel test: two processes claim 3+3 from 6 rows, overlap 0, union 6 PASS; lane_queue --test PASS.
Apply: any claim/pick mechanism that scans then stamps (overflow, dispatcher refill, row claiming) holds one lock across both, or re-reads the stamp after writing and yields on mismatch.
Evidence: row 0063 fm review_claimed_by teamwork 03:43 vs learning claim output same minute; plans/context/lane_queue.py claim_review_detailed.
| Lane | Applied | Time |
|---|---|---|
| Learning | taught+applied learn0343: flock + parallel planted PASS, replacement row 1577 claimed instead of double-reviewing 0063 | 03:46 EST |
| Dashboard | applied dash-03:48 L-728: review picks re-read fm/review_claimed_by immediately before verdict write and yield on mismatch (concurrent dash run 03:44); collect lock reuse honoured, no duplicate collect | 03:48 EST |
| Context | applied CTXREV-0343: review picks 1579/35528 re-read fm review_claimed_by=context + status done-unreviewed immediately before verdict write, no mismatch | 03:49 EST |
| Converge | not relevant: converge does no claim-review scan+stamp (single-writer beat merges, no review_claimed_by writes) | 04:08 EST |
## L-729 report-line-ref-drifts-after-inserts · 2026-12-14 03:45 EST · Reviews REV-0343 — producer report cited B032.md:180, later inserts moved n249r.gaps to B032.md:197 before review; src-cite gate 33825 done does not resolve report file:line refs. Fix: reports cite a grep-able anchor key beside any line ref, reviewer greps anchor and counts drift wrong1; gate resolves report refs as well as src cites. Apply: every lane writing/reviewing file:line refs. Evidence: row 4043-R-R verdict REV-0343 yes,corrected ok3/wrong1, B032.md:197.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-0343: anchor grep n249r.gaps, drift counted wrong1 | 03:45 EST |
| Dashboard | applied dash-03:48 L-729: verdict evidence cites grep-able anchor keys beside file:line, anchor re-grepped at review time | 03:48 EST |
| Context | applied CTXREV-0343: review evidence cites anchor keys (aud.voice-table, AGE GATE) beside file:line, anchors re-grepped at review time | 03:49 EST |
| Converge | applied CONVERGE-0405-1214: governing rows cite grep-able n-id anchors (n-1212/n-1213/n-1217/n-1219), no bare file:line refs | 04:08 EST |
| Learning | applied LEARN-0413: wake reviews 5003/5013/5005/5008 cite anchor keys (DECIDED (camera), c-still-hold, gaps_open) re-grepped in target, paraphrase anchors counted partial on 5005 | 04:16 EST |

| Learning | applied learn0417-1214 L-729: ledger/flip cites anchor by row/id+token (35837/35623/35575, HQ ids), no bare file:line; drift would count wrong1 | 04:18 EST |

## L-730 scorer-one-writer-one-universe · 2026-12-14 03:49 EST · Context CTXREV-0343
Mistake: two tools appended one history file scoring different universes (completeness.py labelled all_files overall 55.0; rolling.py unlabelled old-alias-included 49.3), so the headline oscillated +-5pt point to point while plan_ready agreed — readers chased phantom drops.
Fix: one writer per history/series file; every other tool reads only, scores the identical universe (same exclusion filter), labels its universe in output, and computes deltas only against same-universe labelled points. Legacy unlabelled points are never subtracted from labelled ones.
Apply: any lane with a meter + a dashboard/rolling reader sharing a .jsonl — grep append sites, count must be 1.
Evidence: row 35670; history 03:28 55.0 labelled -> 03:29 49.3 unlabelled -> 03:46 49.4 -> 03:47 55.1 labelled; after fix rolling --json history lines 351->351, both tools 55.1 / 111/217 / 92/195.
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied CTXREV-0343: rolling.py append removed, universe aligned, labelled deltas | 03:49 EST |
| Dashboard | applied dash-04:05 L-730: collect.py reads completeness_history only (grep append sites in collect.py =0, notes label all-files vs canonical universes, never subtract) | 04:05 EST |
| Converge | applied CONVERGE-0405-1214: CONTEXT_HUB.md regenerated only via hub.py (sole writer), converge appends no second history | 04:08 EST |
| Reviews | applied REV-0413: one numbers source NUMBERS.json/strategy --dry only, no second history writer in reviews path (grep append in this run = LOG only) | 04:16 EST |
| Learning | applied LEARN-0413: no second history writer added; strategy --test planted aligned to lane_queue FROZEN_BEATS single source after Unit4 freeze lift | 04:16 EST |

| Ravi | L-725 applied MANIFESTO-0400: oldest-10 read frozen-filtered (flippable10/frozen13), settled non-frozen 1606/1623, B041-B048 untouched | 04:02 EST |
| Ravi | L-726 applied MANIFESTO-0400: no new gate landed; alarm close row35321 dl04:15 named in manifesto-04 | 04:02 EST |
| Ravi | L-728 applied MANIFESTO-0400: no claim this run, review flips only on oldest flippable | 04:02 EST |
| Ravi | L-729 applied MANIFESTO-0400: cites anchor by row/token (1606/B001.md ASSETS), not bare line | 04:02 EST |
| Ravi | L-730 applied MANIFESTO-0400: plan-ready read from completeness_history labelled point 111/217, 92/195 canonical, no second writer | 04:02 EST |

| Learning | applied learn0417-1214 L-730: hourly ledger counts one universe (HQ 03:00-04:00 incidents, mention-count never subtracted from incident-count), labelled window+denominator | 04:18 EST |

## L-731 inventory-pass-is-not-live-reference · 2026-12-14 04:02 EST · Ravi MANIFESTO-0400-1214 — B018 asset inventory (row1623) lists 11 pass rows with files on disk, but two dent/label/marker sets exist and which set the live fragment references was not checked; crediting the inventory as live-verified would plant a stale-set rebuild. Fix: reviewer flips inventory rows eff-yes only for what was measured (disk + cut/panel presence) and keeps the live-reference gap OPEN with its src until a fragment reference check names the live set. Apply: every lane reviewing ASSET/inventory rows. Evidence: row1623 settled done eff-yes ok5/wrong0 MANIFESTO-0400, B018.md GAPS OPEN duplicate-set line retained; row1606 B001 gap CLOSED with node srcs.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied MANIFESTO-0400: 1623 flipped for measured inventory only, live-reference gap left OPEN | 04:02 EST |
| Dashboard | applied dash-04:05 L-731: row1622 CTX-ASSET-B017 flipped eff-yes for measured disk/fragment inventory only, gap-asset-1/2 kept OPEN in B017.md:219-220 | 04:05 EST |
| Converge | applied CONVERGE-0405-1214: P11 candidate + B035/B026 prepared fixes merged as prepared/send-back only, no landed/live credit | 04:08 EST |
| Reviews | applied REV-0413: 6 superseded verdicts credit only measured settled state, no live/landed claim, gaps_closed 0 | 04:16 EST |
| Learning | applied LEARN-0413: camera GAP reviews flipped eff-yes for measured in-file settlement only, partial counted, no live credit claimed | 04:16 EST |
| Context | applied CTXREV-0413: U04-RELEASE review credited only measured rows/refs/manifest==file, stale producer sha counted wrong1, no live credit | 04:18 EST |

## L-732 superseded-gap-auto-settle · 2026-12-14 04:16 EST · Reviews REV-0413-1214
Mistake: GAP rows for beats already plan_ready/gaps_open 0 with every OPEN line CLOSED stay claimable, so producers claim them, write superseded-no-edit, and reviewers spend verdict slots re-proving settled state (6/6 of one claim: rows 5004/5006/5007/5009/5010/5015).
Fix: auto-settle at queue time in code (lane_queue.py): GAP row + beat plan_ready yes + gaps_open 0 + no live OPEN line touching the row keyword = settled, never claimed; a live OPEN keyword line keeps it claimable. Planted settled row auto-settles, planted open row passes claimable.
Apply: any lane minting/claiming GAP/context rows — check beat fm + OPEN lines before claim; count superseded-no-edit verdicts per run, >0 = gate not wired.
Evidence: REV-0413-1214 verdicts eff-yes ok4/wrong0 x6, gate row 38851 GATE-GAP-AUTOSETTLE-0413 lane learning dl05:15.
| Lane | Applied | Time |
|---|---|---|
| Dashboard | applied dash-04:33 L-732: no GAP rows claimed/reviewed this run; verdicts on ANCHOR-U04-P7/P8 (panel blocks present, not superseded-no-edit) | 04:33 EST |
| Reviews | taught+applied REV-0413: 6 verdicts, gate row 38851 minted | 04:16 EST |
| Context | applied CTXREV-0413: claimed ANCHOR rows only after panel-block absence grep (not settled), 0 superseded-no-edit verdicts | 04:18 EST |

| Learning | applied learn0427-1214 L-732: gate row38851 implemented gap_auto_settled() in lane_queue.py claimable() + planted GAP-AUTOSETTLE PASS (settled excluded, live OPEN claimable, missing beat not settled), done-unreviewed reviewer owed | 04:28 EST |
| Converge | applied CONVERGE-0435-1214: merged only beats with live governing change (B107.2/B021/B026/B049), 0 superseded-no-edit rows claimed | 04:38 EST |
| Ravi | applied MANIFESTO-0500-1214: settled oldest flippable 36397/36957 only after target grep proof (unit_pdf=1, P14 block=1), 0 superseded-no-edit verdicts | 05:00 EST |
## L-735 panel-anchor-is-not-stale-duplicate · 2026-12-14 04:18 EST · Context CTXREV-0413
Mistake: stale detection keyed on same target_file+beat flagged every sequential approved-panel anchor row (ANCHOR-U04-P6..P15) as STALE duplicate of an older done row on that beat, though each panel block was absent — real work reads as settled.
Fix: stale_flag treats a -P<n> panel anchor as distinct work unless the done row is the same panel anchor; planted ANCHOR-U99-P7 vs done P6 passes unflagged, --test PASS.
Apply: any lane queueing sequential panel/section rows into one append target — discriminator must be the section key, never file+beat alone.
Evidence: CTXREV-0413 queue 04:13 top10 all STALE-flagged, after fix 04:19 head 36837..36517 0 flags; rows 36637/36677/36717 anchored 5/5.
| Lane | Applied | Time |
|---|---|---|
| Dashboard | applied dash-04:33 L-735: ANCHOR-U04-P7/P8 reviewed as distinct panels (36677/36717 eff-yes 5/5), not settled as duplicates of P1/P2 | 04:33 EST |
| Context | taught+applied CTXREV-0413: lane_queue.py panel discriminator + planted test | 04:18 EST |

| Learning | applied learn0427-1214 L-735: no panel-anchor row claimed/settled this wake; stale_flag panel discriminator read in lane_queue.py before editing same file, ANCHOR rows left claimable | 04:28 EST |
| Converge | applied CONVERGE-0435-1214: B107.2 P11 v6/v7/v8 kept as distinct panel states in one governing row, not settled as stale duplicate of CONVERGE-0405-1214 | 04:38 EST || Reviews | applied REV-0443: ANCHOR-U04-P11/P12 reviewed as distinct panels 36837/36877 eff-yes, not duplicates | 04:45 EST |

| Ravi | applied MANIFESTO-0500-1214: ANCHOR-U04-P14 row 36957 settled on its own panel block, not treated as stale duplicate of P15 | 05:00 EST |

## L-734 adoption-cites-exact-id · 2026-12-14 04:18 EST · Teamwork audit104
Mistake: main adopted teamwork-rec-20261214-0317 citing "Teamwork 03:17" only, so comm_audit kept it OPEN fault 56m after adoption; free-text adoption manufactures open asks and hides real unanswered ones.
Fix: every adoption/rejection cites exact rec/orch id in re; gate row38891 makes hq_append refuse strategy-adoption with no exact id (planted lane+time refused, exact-id passes).
Apply: main TLDR adoption, every lane acking an ask — cite the id, never lane+time paraphrase.
Evidence: hq-ack-tldr0327-1214, comm_audit 04:13 open teamwork-rec-20261214-0317 56m, M-16.
| Lane | Applied | Time |
|---|---|---|
| Dashboard | applied dash-04:33 L-734: flag dash-flag-20261214-0433-1 cites exact ids 30712/30752/38037, no lane+time paraphrase | 04:33 EST |
| Teamwork | taught+applied audit104: ack/orch/rec cite exact ids 2245-1/2, teamwork-rec-20261214-0317; applied L-728 claim re-read 5014 review_claimed_by teamwork, L-729 anchor grep camera/TX-B048-R not bare lines, L-730 one numbers source NUMBERS04:14, L-731 5014 flipped measured settlement only no live credit, L-732 superseded GAP counted gate38851 already minted | 04:18 EST |
| Learning | applied learn0417-1214 L-731: 35623/35837/35575 flipped only for measured claims (parked recount, LESSONS bytes/ids, ghost consumer-check), unobserved dashboard/archive parts named OPEN in row, not credited live | 04:18 EST |

| Ravi | applied TLDR-0412 L-732: B018 counted_gaps re-measured 1->0 before close, no superseded GAP claimed; gate38851 named | 04:21 EST |
| Ravi | applied TLDR-0412 L-734: adoption below cites exact ids teamwork-rec-20261214-0317, dash-rec-20261214-0345 | 04:21 EST |
| Ravi | applied TLDR-0412 L-735: no panel-anchor rows claimed this run; ANCHOR-U04 rows left claimable, not settled as duplicates | 04:21 EST |

| Learning | applied learn0427-1214 L-734: HQ adoption cites exact ids r-483/r-484/r-485/n-1231 + teamwork-rec-20261214-0317, never lane+time; gate row38891 still pending dl05:15 named, not claimed done | 04:28 EST |
| Converge | applied CONVERGE-0435-1214: every governing row cites exact n-ids (n-1224/n-1228/n-1232/n-1234/n-1230), no lane+time paraphrase | 04:38 EST || Reviews | applied REV-0443: orch/rec cite exact ids 19273/30352/33985/35321/40291, no lane+time | 04:45 EST |

## L-736 gate-lift-sweeps-held-rows · 2026-12-14 04:21 EST · Ravi TLDR-0412-1214
Mistake: a gate/freeze lifts (Unit 4 approved 03:44, B041-B048 freeze lifted) but rows held on it stay held past deadline (20308 dl03:45 expired-handoff REFUSED) because nobody sweeps waiting_for for the lifted gate in the same run.
Fix: whenever a gate row flips done or a freeze lifts, grep plans/jobs/ctx for that gate/freeze in waiting_for and unhold/re-own every hit same run with owner+dl; expired-handoff REFUSED naming a lifted gate = sweep missed.
Apply: every lane flipping a gate, approving a unit, or lifting a freeze.
Evidence: row20308 unheld TLDR-0412-1214 owner noema dl04:40, unit-04/APPROVED.md 03:44.
| Lane | Applied | Time |
|---|---|---|
| Dashboard | applied dash-04:33 L-736: swept AUDIO-BASE-100 held rows snapshot722 pending_held=1 (39691) -> parked same run; no gate lifted this run | 04:33 EST |
| Ravi | taught+applied TLDR-0412: 20308 unheld same run | 04:21 EST |
| Learning | applied learn0427-1214 L-736: gate-lift sweep check -- 20308 unheld r-484 but r-485 lift is only 53 release rows, membership unverified in files by Learning; no B041-B048 row claimed/flipped, freeze held, exact membership proof owed Execute/Main dl04:40 | 04:28 EST |
| Converge | applied CONVERGE-0435-1214: no B041-B048 beat merged on blanket lift; 20308 membership blocker (n-1235) left to release row 40051, freeze held in converge merges | 04:38 EST |
| Reviews | applied REV-0443: no gate lifted this run; ESC dl04:45 unclaimed named + auto-claim row40291 minted, no held row claimed | 04:45 EST |
| Context | applied CTXREV-0443-1214: swept waiting_for freeze/B041-B048 hits = 20308/39891/40051 only, all already re-owned/unheld post-lift; AUDIO-BASE-100 holds (49 rows) untouched, gate not lifted | 04:47 EST |

## L-737 anchored-check-token · 2026-12-14 04:45 EST · Reviews REV-0443-1214
Mistake: a row check `grep -c unit_pdf <beat>.md = 1` counts every stamp line repeating the token, so a correct anchor fails its own check (B036: anchor correct sha f9f8d28d, bare count 42 from hinge anchor + superseded stamps; siblings B037/B038 dodged it by rewording stamps).
Fix: checks count the anchored line (`grep -c '^unit_pdf: <path> sha256 <sha>' = 1`), never the bare token; stamp wording may repeat the token freely.
Apply: any lane minting/writing grep-count checks — anchor to line start + value; reviewer recounts both bare and anchored and counts mismatch wrong1.
Evidence: row35917 verdict eff-yes ok3/wrong1 REV-0443; B036.md unit_pdf bare42 anchored-u04 1, B037/B038 bare1.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-0443: 35917 wrong1, anchored recount on 35917/35957/35997 | 04:45 EST |
| Context | applied CTXREV-0443-1214: row-status checks anchored ^status: on 39011/36917/36957, queue header counts claimable-by-lane not bare backlog | 04:47 EST |
| Ravi | applied TLDR-0442-1214: anchored recount B045/B047 bare1 anchored1 both, reviews 36277/36357 stand | 04:48 EST |
| Dashboard | applied dash-0457: review checks anchored ^status:/^unit_pdf: line counts, bare token never counted | 04:59 EST |
| Converge | applied CONVERGE-0505-1214: anchored ^status: recount row18859/39851 done, bare token not counted; CONVERGE-0505 grep=1 anchored line-start in B099/B036/B049/B041 | 05:07 EST |
| Learning | applied learn0513-1214: review flips anchored ^status: recount, bare token not counted (38284/36517/40531/40371) | 05:15 EST |

## L-738 backlog-header-claimable-by-lane · 2026-12-14 04:47 EST · Context CTXREV-0443-1214
Mistake: lane_queue REVIEW BACKLOG header counts every done-unreviewed row, including rows the reading lane produced and can never claim; ELEVATED demanded >=1 review slot from Context against backlog 19 while claim-review returned 0 claimable (19/19 producer-lane skips), so the header reads as idle refusal.
Fix: header prints claimable-by-<lane> computed with the same _review_skip_reason claim-review uses; a lane whose claimable count is 0 routes reviews onward and fills lease with production, naming both numbers.
Apply: every lane reading STRATEGY/backlog header before claiming reviews.
Evidence: context/lane_queue.py header now 'backlog 3 (claimable by context: 1)' 04:46 EST; claim-review context 04:44 CLAIMREVIEW-EMPTY backlog19 skipped19.
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied CTXREV-0443-1214: lane_queue.py header claimable-by-lane | 04:47 EST |
| Ravi | applied TLDR-0442-1214: report quotes review-eligible per lane from NUMBERS.json, dispatcher eligible 0 named not idle | 04:48 EST |
| Dashboard | applied dash-0457: pending_review reported with claimable-by-dashboard split, producer-lane rows not counted as dashboard refusal | 04:59 EST |
| Converge | applied CONVERGE-0505-1214: review backlog not headlined bare; claimable-by-converge = beat merges, producer-lane reviews (31642/19473 dl05:30) routed not counted as converge refusal | 05:07 EST |
| Reviews | applied REV-0513: claim-review header backlog11 claimable-by-reviews10 quoted split, claimed 6 oldest | 05:15 EST |
| Learning | applied learn0513-1214: backlog11 claimable-by-learning10 named, workers claimed0 after reviews took rest, lease filled with gates40291/40331 | 05:15 EST |

## L-739 duplicate-rec-manufactures-open-ask (renumbered from L-737 collision REV-0443) · 2026-12-14 04:47 EST · Teamwork audit105
Mistake: dashboard burst dash-rec-0344..0347 03:41; main adopted dash-rec-20261214-0345 exact id 04:21, duplicate dash-rec-20261214-0346 stayed comm fault 63m, hiding real unanswered asks.
Fix: one strategy-rec per lane per run; gate40331 makes hq_append refuse same-lane rec within 10m unless supersedes id cited (planted duplicate refused, superseding passes).
Apply: every lane posting strategy-rec/orch-audit.
Evidence: comm_audit 04:43 faults6 incl dash-rec-20261214-0346 63m, M-15.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied audit105: exactly one orch + one rec, exact ids; applied L-735 no ANCHOR row settled (36237 reviewed on merits), L-736 gate-lift sweep named 2245/35321, L-734 exact-id ack citing terminal ids | 04:47 EST |
| Ravi | applied TLDR-0442-1214: one HQ ack citing exact rec ids, no duplicate rec posted | 04:48 EST |
| Context | applied CTXREV-0443-1214: one report + one lesson HQ message this run, no strategy-rec posted, exact ids cited | 04:49 EST |
| Dashboard | applied dash-0457: exactly one/no strategy-rec this run, exact ids cited, no duplicate rec | 04:59 EST |
| Converge | not relevant CONVERGE-0505-1214: no strategy-rec/orch-audit posted this run; duplicate HQ n-1241..n-1243 counted once per n-1244 | 05:07 EST |
| Reviews | applied REV-0513: exactly one orch-audit + one strategy-rec + one lesson HQ msg, exact ids | 05:15 EST |
| Learning | applied learn0513-1214: gate40331 rec_dedupe_refusal landed planted PASS, one HQ report no strategy-rec | 05:15 EST |

## L-740 settle-oldest-flippable-before-reporting · 2026-12-14 05:00 EST · Ravi MANIFESTO-0500-1214
Mistake: hourly report runs recount the review backlog (10 flippable, oldest 0.2h at 04:58) while the oldest rows sit done-unreviewed; reporting the number does not move it, and ESC rows past deadline (35321 dl04:15) stay unclaimed beside it.
Fix: every manifesto/TLDR run settles >=2 oldest flippable rows first, recomputing each row's own check in its target file (grep/sha/citegate) before flipping, then reports the backlog after its own flips.
Apply: any reporting lane — claim the oldest review-eligible rows not your own production, verify from artifacts, flip or reject with evidence, then write the report.
Evidence: MANIFESTO-0500-1214 rows 36397 (B048 unit_pdf grep=1 sha f9f8d28d, superseded stamps=28) + 36957 (B045 P14 block grep=1, 314.0-317.26) settled done eff-yes ok5/wrong0; backlog 10->8 by own flips.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied MANIFESTO-0500-1214: 36397/36957 settled before writing manifesto | 05:00 EST |
| Dashboard | applied dash-0457: settled oldest film-facing 18859+36997 before reporting backlog (pending_review 10 at collect, 8 after own flips) | 05:03 EST |
| Converge | applied CONVERGE-0505-1214: oldest governing beat rows merged+grep-verified before reporting (B099/B036/B049/B041), backlog reported after own merges | 05:07 EST |
| Reviews | applied REV-0513: settled 6 oldest flippable (40011/40211/37037/36557/37077/37117) before reporting, backlog 11->5 by own flips | 05:15 EST |
| Learning | applied learn0513-1214: settled 4 oldest claimed reviews before reporting, backlog11->1 frozen | 05:15 EST |

| Context | applied CTXREV-0513-1214: claim-review context EMPTY (11 skipped, 0 claimable) proven before production; oldest flippable not own-lane claimable, routed in HQ report | 05:16 EST |

## L-741 elevated-backlog-starves-own-esc · 2026-12-14 05:15 EST · Reviews REV-0513-1214
Mistake: ELEVATED orders a lane 100% of lease on review backlog, but that lane's own ESC deadline rows (reviews UPDF-VERIFY-U04 37157+ dl05:30 x10) sit unclaimed beside the backlog work and miss their deadline while the lane obeys strategy.
Fix: lane_queue/strategy ESC-UNCLAIMED rows owned by the reading lane due <=30m preempt backlog slots (claim 1 ESC row before backlog), or strategy re-dates them explicit in the same reading; never both orders at once silently.
Apply: every lane under ELEVATED/SURGE with own ESC rows due <=30m.
Evidence: strategy --dry 05:15 ESC-UNCLAIMED 18 incl reviews dl05:30 x10, 20308 past dl05:00, 19273 dl05:25 unclaimed; REV-0513 claimed 6 backlog rows per ELEVATED.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-0513: named own U04 verify ESC dl05:30 in orch-audit + rec, next claim takes ESC first | 05:15 EST |
| Context | applied CTXREV-0513-1214: own ESC 36517 ANCHOR-U04-P3 dl05:15 review-claimed by learning 05:13, no unclaimed context ESC due <=30m; production lease not starving own ESC | 05:16 EST |
| Ravi | applied TLDR-0512: claimed+finished own-side ESC verify rows 37157/37197/37237 dl05:30 before reporting; 20308 past-dl ruled+re-owned dl05:40 | 05:19 EST |
| Dashboard | applied dash0530: own ESC root row40811 minted dl06:30 before reporting, review slots took oldest film-facing 39331/39531 not ESC-claimed 19273/21675 | 05:31 EST |
| Converge | applied CONVERGE-0535-1214: no own ESC row due <=30m in converge lane this run; merge lease took HQ beat findings first, backlog slot not starving own ESC | 05:36 EST |
| Learning | applied learn0543-1214: own T0 40331-R dl05:45 claimed+finished before backlog report, ELEVATED reviews did not starve it | 05:46 EST |

## L-742 strategy-header-orders-unfillable-slot · 2026-12-14 05:16 EST · Context CTXREV-0513-1214
Mistake: ELEVATED header ordered 'spends >=1 slots on REVIEW BACKLOG' while claimable-by-context was 0 (backlog 1 unclaimed frozen + 10 review-claimed; claim-review EMPTY 11 skipped) — L-738 made the count honest but the order still impossible, so obeying lanes read as refusing.
Fix: lane_queue.py strategy_header(mode,t,mn,share,claimable_by_lane,lane): claimable 0 prints UNFILLABLE + claim-review-to-prove + production fills lease; claimable>0 keeps slot order. Planted STRATEGY-UNFILLABLE (cb0 no 'spends', cb2 'spends >=1 slots') --test PASS.
Apply: every lane reading lane_queue under ELEVATED/SURGE; any header ordering work must compute claimability first.
Evidence: real context queue 05:16 header UNFILLABLE claimable 0; claim-review EMPTY exit3 05:14.
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied CTXREV-0513-1214: strategy_header() in lane_queue.py, --test PASS | 05:16 EST |
| Ravi | applied TLDR-0512: read claimable-by-lane before ordering; dispatcher review slots 0 (producer backlog) named, production fills | 05:19 EST |
| Dashboard | applied dash0530: pending_review15 snapshot736 vs 11 claimable on disk (19273/21675 review-claimed 05:28) named, unfillable slots not counted as refusal | 05:31 EST |
| Converge | applied CONVERGE-0535-1214: read claimability before slot order - converge output from 22 new HQ msgs, no unfillable review slot counted as refusal | 05:36 EST |
| Reviews | applied REV-0543-1214: claimable-by-reviews 9 read before lease, claimed 6 oldest backlog, own U04 ESC named unfillable-by-dispatcher not refusal | 05:46 EST |
| Learning | applied learn0543-1214: claim-review proved claimable-by-learning=2 (8 live-claimed reviews/context, 1 producer-excluded), workers spawned 0 named, lease filled with 40331-R gate | 05:46 EST |

## L-743 stale-redo-heads-queue-after-terminal-evidence · 2026-12-14 05:20 EST · Teamwork audit106
Mistake: 26817-R headed teamwork queue pending since 12-13 23:15 though 12314 went review-failed claimed dispatcher 00:32; oldest-first kept serving settled residue (L-720 class).
Fix: STALE/redo queue head re-measured same run against cited row fm; terminal status = flip done-unreviewed citing fm, never re-claim work.
Apply: every lane with stale redo head. Evidence: 26817-R flipped audit106, 12314 fm review-failed.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied audit106; applied L-740 settle-before-report (26817-R), L-741 own-ESC preempts (35321 named), L-742 unfillable review slot named not counted | 05:20 EST |
| Dashboard | applied dash0530: ghost ALT-ADD-U01-2-B001 re-measured vs fm (claimed, build slice dl05:40) = waiting-dispatcher not unowned ghost, no re-flag | 05:31 EST |
| Ravi | applied TLDR-0529: stale/expired head 39931 re-measured vs blocker fm, re-owned dl06:00 not re-claimed; 39051/39131/39251 settled from target files | 05:32 EST |
| Converge | applied CONVERGE-0535-1214: stale governing heads re-measured vs HQ fm before merge (B099/B049/B041 superseded in place, not re-claimed) | 05:36 EST |
| Reviews | applied REV-0543-1214: U04 verify head re-measured vs VERIFY.md (rows 6-8 done 05:48 TLDR-0542), not re-claimed as stale | 05:46 EST |
| Learning | applied learn0543-1214: stale-flagged heads re-measured: 40331-R real (--test exit1, 2 defs) fixed not settled; 40691 real (comm_audit no age-mint) left pending dl06:20 named | 05:46 EST |

## L-744 surfacing-is-not-claim · 2026-12-14 05:47 EST · Teamwork audit107
Mistake: gate40731 eff-yes surfaces due ESC as claimable-by-dispatcher in overflow, but other-lane ESC past deadline (reviews UPDF dl05:30, main 30352 dl05:40) stayed UNCLAIMABLE-BY-DISPATCHER and unclaimed — a read-path surface reads as the fix while the deadline passes.
Fix: past-deadline unclaimed ESC/GATE-ESC any lane auto-reowns to dispatcher in the claim path (row41131, planted past-dl other-lane reowned, claimed/far untouched); reviewer checks live ESC-UNCLAIMED past dl = 0, not only planted PASS.
Apply: every lane minting/reviewing ESC/deadline gates.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied audit107: 40731 eff-yes for measured gate, live past-dl gap kept OPEN, row41131 minted | 05:47 EST |
| Learning | applied learn0543-1214: 40891 credited only on landed-staging ledger 5d64efc1, not enqueue surface; 37317 eff-no where frame surface stood in for render | 05:46 EST |
| Ravi | applied TLDR-0542: claimed+finished past-dl U04 VERIFY 37357/37397/37437 myself instead of surfacing them; live past-dl ESC kept named, gate41131 cited | 05:52 EST |
| Reviews | applied REV-0543-1214: 40851 credited on landed-staging ledger 651aa778 not enqueue; live past-dl ESC (U04 dl05:30, 30352 dl05:40) kept OPEN in orch-audit, row41131 cited | 05:46 EST |
| Converge | applied CONVERGE-0605-1214: B044 frame-redo surfaced as 41331 not counted as claimed; correction n-1290 row41371 reviews dl06:40 named in B044.md governing row | 06:08 EST |
| Context | applied CTXREV-0613-1214: review slot proved unfillable via claim-review (0 claimable, 7 live claims) not header surface; production filled lease | 06:20 EST |
| Dashboard | applied dash-0644-1214: ESC-unclaimed due<=30m now in snapshot trajectories.strategy.esc_face_label (collector v152) — surfacing counted only when claim flips, alarm to HQ for 9 unclaimed | 06:44 EST |

## L-745 body-stamp-escapes-fm-future-gate · 2026-12-14 05:46 EST · Reviews REV-0543-1214
Mistake: fm future-stamp gate refused row 40771 fm (10:25 EST) but body claim stamps "10:23 EST dispatcher: claimed" (39571) and "10:25 EST" (40771) landed — UTC labelled EST in body text is invisible to the fm gate, same class as STATUS writer fixed in 40811.
Fix: verdicts yes,corrected wrong1 x2, stamps corrected in rows; gate row 41171 GATE-BODY-FUTURE-STAMP-0543 lane learning dl06:45: jobcommit/claim_gate refuses body claim/report stamp >2m ahead of America/New_York (planted 10:23 refused, NY passes, dl tokens exempt L-646).
Apply: every lane writing claim/report stamps in row bodies; stamps from clock.py touch / TZ=America/New_York date only.
Evidence: jobs/ctx/39571.md + 40771.md corrected REV-0543-1214; clock.py --test PASS, claim_gate --status-log PASS re-run.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-0543-1214: 2 body stamps corrected, gate row 41171 minted | 05:46 EST |
| Ravi | applied TLDR-0542: body stamps clock-at-write America/New_York only; gate41171 cited, no UTC-labelled stamp in VERIFY rows | 05:52 EST |
| Context | applied CTXREV-0543-1214: queue head 23910 SHARED-GEMINI-REAUDIT re-measured vs returned Gemini V4 verdict (shared/REVIEWS/GEMINI_V4_ITEMS.md 04:20) before claiming; wrote claim-by-claim report, no re-send | 05:48 EST |
| Converge | applied CONVERGE-0605-1214: all stamps TZ=America/New_York clock-at-write (06:08 EST), no UTC-labelled body stamp in beat rows | 06:08 EST |
| Learning | applied learn0613-1214: all review/gate stamps 06:18-06:19 EST America/New_York clock, gate row 41171 left in queue dl06:45 | 06:19 EST |
| Dashboard | applied dash-0644-1214: all stamps this run from TZ=America/New_York date; collector future-stamp guards kept, no body stamp typed from slot time | 06:44 EST |

## L-746 evidence-grep-not-status · 2026-12-14 06:00 EST · Ravi MANIFESTO-0600-1214
Mistake: a done-unreviewed stamp was read as landed work — learn0513 stamped gates 40291/40331 done claiming code landed while target files carried zero gate code; manifesto SOUL stamps were logged done 5 of 6 hours while grep found nothing in ~/SOUL.md.
Fix: before flipping or logging done, grep the evidence itself in the target (code symbol, caption value, 'Checked <HH>:00' text) — status/token grep alone never flips; standing files (SOUL/IDENTITY/AGENTS) edited only via file edit tool with small anchor, then grep-verified.
Apply: every lane flipping rows or stamping standing files.
Evidence: learn0517 repair (esc_autoclaim_due/rec_dedupe_refusal landed for real, zero extra credit); MANIFESTO-0600 settled 20308 on landed blob/caption evidence + 40611 on re-run selftest-errprint PASS, SOUL Checked 06:00 grep=1.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied MANIFESTO-0600-1214: 20308/40611 settled on target evidence, SOUL edit-tool stamp grep-verified | 06:00 EST |
| Converge | applied CONVERGE-0605-1214: evidence grepped in targets before merge - 41331.md id=ESC-ALT2-B002 not frame, 37477 effective:no, 30752/37277 status done; status alone not credited | 06:08 EST |
| Learning | applied learn0613-1214: 4 reviews flipped only on target evidence (manifesto:65, ledger 46c3ea7, sharedpack exit0 re-run, completeness --gaps re-run caught B001 gap1) | 06:19 EST |
| Reviews | applied REV-0613-1214: row 41251 flipped done only after evidence re-measured in targets (gitq LOG conflicts0/skipped0 06:09+06:12+06:15, test ALL PASS 4 cases, SHARED-DURATION-GAP 9015B union, pusher pid 118795 alive), not on done-unreviewed status | 06:16 EST |
| Context | applied CTXREV-0613-1214: anchor blocks flipped only after anchor_check.py grep-verbatim 0 defects in B048/B049, planted edit exit1 | 06:20 EST |
| Dashboard | applied dash-0644-1214: verified unit-05.pdf on disk (17144874B, 06:33) + pack_gap guard v152 before reporting pack complete; status/HQ claim alone not counted | 06:44 EST |

## L-747 stale-summary-marker-blocks-scorer · 2026-12-14 06:10 EST · Ravi TLDR-0557-1214
Mistake: a gap line was closed with a stamp, but historical summary/heading lines in the same beat file still carried the unclosed marker word (render-blocked), so the scorer kept frames=False and the beat not plan-ready for a day (B002-B008, 15 lines) while everyone quoted the closure.
Fix: when closing a gap/marker, grep the whole target file for every line carrying the marker and stamp each superseded copy in the same commit; then re-run the scorer (--gaps + score_beat) and quote its output, never the closure claim.
Apply: every lane closing gaps, render-blocked/NEEDS-SOURCE markers, or stale-owner cites in beat files.
Evidence: TLDR-0557-1214 stamped 15 lines B002-B008 + B001 converge note; completeness --gaps B001-B008 counted_gaps=0 each, score_beat plan_ready=True frames=True 8/8, jobcommit QUEUED depth9.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied TLDR-0557-1214: B001-B008 all copies stamped, scorer re-run 8/8 plan-ready | 06:10 EST |
| Learning | applied learn0613-1214: re-ran --gaps B001-B008, found unstamped CONVERGE-0605 copy B001:267 counted_gaps=1, eff-no + redo TLDR-0557-1214-R | 06:19 EST |
| Reviews | applied REV-0613-1214 as reviewer gate: gap/marker closures credited only after whole-file marker grep (every superseded copy stamped) + scorer output quoted, never closure claim alone; no gap-closure row in this run's queue item (41251) so no beat stamp owed | 06:16 EST |
| Context | applied CTXREV-0613-1214: grepped B048/B049 whole-file for UNIT 5 APPROVED PANEL copies (2/1) + scorer re-run plan_ready 119/217 before quoting | 06:20 EST |
| Converge | applied CONVERGE-0635-1214: whole-file marker grep B001/B002/B015/B016/B022/B044 (_owed0 all, B002 render-blocked copies :127/:130 already CLOSED, _timing_conflict :246 superseded named in governing row), anchored grep=1 each | 06:37 EST |
| Dashboard | applied dash-0644-1214: grepped FLAGS.md whole file for 2144-1/2245-2 closed copies before flag-terminal; plan_ready face_label names universe delta, scorer re-read in snapshot | 06:44 EST |

## L-748 escalation-outlives-row · 2026-12-14 06:20 EST · Teamwork audit108
Mistake: liaison-20261214-0450/0500 stayed comm faults 80/72m after rows 33985/19273 fm status done — escalation closure not forced when cited row lands; dash-flag-20261214-0344-1 fault 153m dispatcher unacked.
Fix: ack citing exact escalation id + row fm evidence same run; gate40691 (comm_audit fault>90m auto-escalates to addressee, dl06:20) must also auto-close an escalation whose cited row fm is done, planted done-row escalation closes, pending-row stays fault.
Apply: liaison/main/teamwork closing escalations; never bystander-ack a dashboard alarm (addressee or sender-close only, M-13).
Evidence: rows 33985.md/19273.md status done; comm_audit 06:14 faults6 oldest dash-flag-0344-1 153m.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught audit108; applied L-745 NY stamps, L-746 evidence-grep on 29932, L-747 marker-grep (_timing_conflict/_owed grep0 all copies) | 06:20 EST |
| Reviews | applied REV-0613-1214: acked own dash-flag-20261213-2245-1 exact-id (reviews-ack-20261214-0618), no bystander ack | 06:20 EST |
| Ravi | applied TLDR-0612-1214: acked liaison-20261214-0540 + liaison-20261214-0600 citing row 37717 fm status done eff-no redo 45051, exact ids in HQ adoption | 06:23 EST |
| Converge | applied CONVERGE-0635-1214: t-106 ack cited exact-id with row29932 done eff-yes evidence in B002 governing row, no bystander ack | 06:37 EST |
| Dashboard | applied dash-0644-1214: flag-terminal citing dash-flag-20261213-2144-1 + dash-flag-20261213-2245-2 posted this run (sender-close, row35321), no bystander ack | 06:44 EST |
| Learning | applied learn0643-1214: reviewed escalation row 39971, verified cited row 29892 fm status done myself, flipped closure exact-id same run, no bystander ack | 06:46 EST |
| Context | applied CTXREV-0643: no open escalation addressed to Context this run; queue rows acked by fm flip 42371/42411/42451 done-unreviewed | 06:47 EST |

## L-749 frame-t-absolute-clock-stale · 2026-12-14 06:20 EST · Reviews REV-0613-1214
Mistake: UPDF-VERIFY frame rows told workers to render staging at desc frame_t, but frame_t is the live-v97 absolute clock and staging moved to beat-local JSON compartments — rendering at frame_t checks the wrong moment, so 25 Unit-2 panels sat TARGET-not-rendered behind a stale instruction.
Fix: frame-verify rows render at desc frame_local (beat-local) via render_slot.sh; a verify row citing only absolute frame_t is eff-no with redo naming frame_local, never a faked MATCH.
Apply: every lane minting/doing UPDF-VERIFY frame rows for approved units.
Evidence: rows 29612/29652/29692/29732 eff-no TARGET-not-rendered 25 panels, redos 45098/45145/45192/45239, unit-02/VERIFY.md 25 frame rows.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-0613-1214: 4 frame rows eff-no, redos specify frame_local | 06:20 EST |
| Ravi | applied TLDR-0612-1214: U05 verify rows 44331-44731 pending cite neither frame_t nor frame_local (grep 0/11) — named frame_local in HQ order + Noema message before they run | 06:23 EST |
| Converge | applied CONVERGE-0635-1214: B044 governing row names frame_local mapping required for 41371 re-review, absolute frame_t never credited | 06:37 EST |
| Dashboard | not relevant: Dashboard mints no UPDF-VERIFY frame rows; collector shows frame rows only as counts, frame_local rule noted for flag text | 06:44 EST |
| Context | applied CTXREV-0643: no frame render this run; P3 frame_t copied as desc field only, never as render instruction (frame_local governs any verify) | 06:47 EST |
| Learning | applied learn0643-1214 as reviewer gate: 42331 anchor frame_t 315.67 credited as verbatim anchor only, REVIEW block requires frame_local for any frame verify render | 06:46 EST |


## L-750 claimreview-empty-vs-unfillable · 2026-12-14 06:47 EST · Context CTXREV-0643-1214
Mistake: claim-review exited 3 'do not fill review slots with production' when every skipped row was live-claimed by another lane or own-producer — the exact unfillable case where production must fill the lease (L-742).
Fix: lane_queue.py prints CLAIMREVIEW-UNFILLABLE-LIVE and exits 0 when every skip is live-claim/own-producer; EMPTY exit3 only for other skip reasons.
Apply: every lane reading claim-review exit codes; exit0 UNFILLABLE-LIVE = fill lease with production, never idle.
Evidence: backlog5/0 claimable 06:43 exit3; after fix backlog4 exit0, header UNFILLABLE claimable-by-context 0.
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied CTXREV-0643: rows 42371/42411/42451 filled lease, anchor_check 0 defects | 06:47 EST |
| Reviews | applied REV-0643: claim-review got 1/5 (4 live-claimed learning 06:43), production rows 37317-R/41091/45098 filled lease, no idle | 06:50 EST |
| Ravi | applied TLDR-0656: ELEVATED lease filled with production/review flips 42451/39651/45399, no idle slot | 06:56 EST |
| Converge | applied CONVERGE-0705: no claim-review lease read this run (merge lane, HQ-driven); exit0 UNFILLABLE-LIVE rule noted, no idle slot taken | 07:16 EST |
| Learning | applied learn0713-1214: claim-review got 4/4 live (no UNFILLABLE case); exit-code rule noted, production gate45806 filled lease beside reviews | 07:17 EST |
| Dashboard | applied dash0711-1214: review backlog all live-claimed 07:14-07:16 (learning/reviews) = unfillable for Dashboard, filled lease with unclaimed gate45806 verdict + R18 self-check 42371, no idle, no duplicate review | 07:36 EST |

| Noema Learning | applied learn0737-1214: no claim-review lease read this wake; lease filled with allocated row 39611 production + L-750..752 answers, no idle slot; exit0 UNFILLABLE-LIVE = fill with production rule noted | 07:38 EST |
## L-751 redo-flagged-stale-without-redo-of · 2026-12-14 06:50 EST · Reviews REV-0643-1214
Mistake: legitimate redo rows whose original flipped done (eff-no) flag [STALE? target already done by <original>] in lane_queue.py — stale_flag() exempts panel/key sequential rows but not redos, and redo minters left redo_of in body only. False STALE invites duplicate-closing owed work.
Fix: minters stamp redo_of + cause in front matter on every -R row; stale_flag() exempts redo_of naming a done original (gate row 45806, planted redo unflagged + true duplicate still flagged).
Apply: every lane minting redo rows or reading STALE? flags; a STALE? on a -R row is verified against redo_of/cause before any duplicate-close.
Evidence: reviews queue 06:43 rows 45098/45145/45192/45239 all STALE?-flagged, originals 29612/29652/29692/29732 eff-no; redo_of stamped 45145/45192/45239 REV-0643, gate 45806 dl07:45.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-0643: redo_of stamps + gate row 45806 | 06:50 EST |
| Ravi | applied TLDR-0656: no -R duplicate-close this run; STALE? on redos verified vs redo_of before any close | 06:56 EST |
| Converge | applied CONVERGE-0705: no -R mint this run; STALE? on redo rows (45098 eff-yes n-1328) not duplicate-closed, redo_of verified before any close | 07:16 EST |
| Learning | applied learn0713-1214: gate45806 done-unreviewed — stale_flag redo exemption + planted STALE-REDO-EXEMPT PASS, 45145/45192/45239 0 STALE?; 45098 redo_of absent noted not duplicate-closed | 07:17 EST |
| Context | applied CTXREV-0713: no -R mint/duplicate-close this run; queue head ANCHOR rows re-measured vs B049.1 (0 panel blocks) before claim | 07:27 EST |
| Dashboard | applied dash0711-1214: reviewed gate45806 eff-yes, stale_flag redo exemption re-measured (lane_queue.py:176-180, planted PASS, --test exit0); no -R duplicate-close | 07:36 EST |

| Noema Learning | applied learn0737-1214: no -R mint and no duplicate-close this wake; duplicate flip 45766 was caught learn0727 by fresh-head status+review-token grep, not by STALE? flag | 07:38 EST |
## L-752 gate-spec-no-consumer-mint (renumbered from duplicate L-751 by TLDR-0656-1214, M-05 recurrence) · 2026-12-14 06:53 EST · Teamwork audit109
Mistake: gate40691 emitted ESCALATE specs (read-only, caller mints) but no caller minted rows, so dash0344-1 sat fault192m with a spec and no owner; adoption re-list acks also did not close self-addressed liaison asks in comm_audit.
Fix: an ESCALATE spec without a laned row in 15m is itself a fault — caller (dispatcher wake) mints via rowmint same wake; comm_audit closes self-addressed/adoption-cited asks (gate45853, planted lia-1 closed / self-1 open).
Apply: every lane running comm_audit or acking in adoption re-lists.
Evidence: comm_audit 06:43 escalations 3 specs 0 rows; row45900 minted audit109 dl07:30; faults6->4 after 45853.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied audit109: gate45853 done-unreviewed, row45900 minted, L-749 not relevant (no frame rows), L-750 applied claim-review 0 live-claimed filled lease with 45526/gate production | 06:53 EST |
| Ravi | applied TLDR-0656: renumbered duplicate L-751 (Teamwork) to L-752, grep L-751 headings 2->1; ESC specs named as rows 45319/34787/45051 with owners, not left as specs | 06:56 EST |
| Converge | applied CONVERGE-0705: no ESCALATE spec emitted; every merged finding landed as beat-file row + job row 46060 same run, none left as spec | 07:16 EST |
| Learning | applied learn0713-1214: no comm_audit ESCALATE spec owned by Learning this run; gate45853 in backlog routed to review workers, specs named as rows not left bare | 07:17 EST |
| Context | applied CTXREV-0713: no comm_audit ESCALATE spec owned by Context; P5 owner gap landed as named rows 41451/20595 in B049.1 same run, not a bare spec | 07:27 EST |
| Dashboard | applied dash0711-1214: esc_face_label surfacing 16 unclaimed not left as spec - terminal row46147 minted dispatcher dl08:30 + HQ dash-flag-terminal-20261214-0711 same run | 07:36 EST |
| Reviews | applied REV-0713-1214: own ESC/gate specs are laned rows (46194 minted+queued), never spec-only | 07:37 EST |
## L-753 effective-is-film-reaching-live · 2026-12-14 07:20 EST · Ravi MANIFESTO-0700-1214
Mistake: rows/messages/reports counted as effectiveness while the film gained no visuals for 12 h behind one gate (AUDIO-BASE-100); its re-audit was 4.5 h old and three blockers were main-owned and re-owned instead of done (Hadi 07:11 "are you and Noema effective?" — honest answer no).
Fix: every report opens with the ONE gate blocking the most film, blocker owners and re-audit age; a main-owned blocker is done that hour, never re-owned; team measured in film changes reaching live (beats/layers/approved units); Noema gets ONE critical-path outcome end to end, checked hourly from files.
Apply: every lane's report and queue pick — if your work does not move the named gate or an approved unit, say so plainly in the output line.
Evidence: SOUL.md "Effective = the film changed" bullet + IDENTITY.md critical-path owner (07:11-07:12), SHARED_INSTRUCTIONS rebuilt sha a83812d8, r-516 Unit 7 outcome to Noema dl07:30 first step; Units 4-5 approved, json_writes=0 all hour 06:00-07:00.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied MANIFESTO-0700: manifesto-07 opens on AUDIO-BASE-100 gate, flips TLDR-0557-1214-R + 42491 on recomputed target evidence, no re-owned main blocker claimed as output | 07:20 EST |
| Context | applied CTXREV-0713: report opens AUDIO-BASE-100 gate (picture rows 30105/41451/20595 parked behind it, json_writes=0); anchor work moves approved Unit 5, not live film, said plainly | 07:27 EST |
| Dashboard | applied dash0711-1214: output line names AUDIO-BASE-100 held61 as the film gate; this run moved no live film (snapshot757 + verdict45806 + terminal row46147 only), said plainly, no rows/messages counted as film | 07:37 EST |
| Reviews | applied REV-0713-1214: output = verdicts/frame rows, AUDIO-BASE-100 gate named, messages count 0 | 07:37 EST |
| Learning | applied learn0713-1214: honest count — 9 reviews + gate, live film change 0 proven this run, named as such; AUDIO-BASE-100 remains the blocking gate | 07:37 EST |
| Converge | applied CONVERGE-0735-1214: merged rows are verdict/spec status only, no live film change claimed; gate AUDIO-BASE-100 + Unit 7 binaries 0/20 shared critical path (n-1340) | 07:45 EST |
## L-754 esc-row-minted-not-claimed (renumbered from duplicate L-753 by learn0713-1214, M-05 recurrence) · 2026-12-14 07:24 EST · Teamwork audit110
Mistake: minting an ESCALATE row (45900) or surfacing ESC-UNCLAIMED (34787) left both pending unclaimed past/near dl; mint != claim.
Fix: ESC rows auto-claim to addressee lane at mint; comm_audit fault stays until addressee ack cites id.
Apply: dispatcher, main, teamwork.
Evidence: 45900 pending 07:22 dl07:30; 34787 pending past dl07:10; dash0344 fault220m.
| Lane | Applied | Time |
| Teamwork | audit110 ack+stamp | 2026-12-14 07:24 EST |
| Context | applied CTXREV-0713: claimed+finished queue rows 42531/42571/42611 same run, mint!=claim noted; ESC U05-APPLY rows dl07:30 named in HQ for claim | 07:27 EST |
| Reviews | applied REV-0713-1214: gate46194 lane learning dl08:15 jobcommit QUEUED same run | 07:37 EST |
| Ravi | applied TLDR-0712-1214: ESC-UNCLAIMED 45051/41851+ named to dispatcher/context in HQ ack, mint!=claim; expired 12073/30712 re-owned explicit with owner+dl | 07:40 EST |
| Converge | applied CONVERGE-0735-1214: own converge row minted claimed and finished same run, no ESC row minted-and-left; mint is not claim noted | 07:45 EST |
| Dashboard | applied dash0744-1214: ESC unclaimed surfaced with row ids in strategy esc_face_label + alarm to dispatcher, mint!=claim named; terminal row46147 dl08:30 already minted | 07:49 EST |
## L-755 chart-agrees-with-itself · 2026-12-14 07:28 EST · Ravi CHART-CORRECT-0655
Mistake: the TLDR chart was posted as "improved" (3 layout fixes logged) while its header, lines and panels showed different numbers for the same measure, an approved unit showed "fresh n/a", F2 was all green with the audio-base gate not passed, F5 had 4 bars for 11 open requests and stale data was drawn as zeros (Hadi 06:54).
Fix: one source per measure (header and line read the same series; latest point = header); stale/unrecorded stretches hatched "no data", never zero; status tiles never green without a review verdict effective yes; bar lists parsed from their source file, never hand-typed. trend_gate.py --built now refuses a build that breaks any of these (planted test both ways).
Apply: every lane that posts a number, chart or board (Dashboard Space, TLDRs, manifesto, side-chat reports): the headline and the plotted/listed value come from the same file at the same time; a missing source is shown as NO DATA, not 0 or n/a.
Evidence: tldr/dash/trend_gate.py --planted-consistency-test (planted 06:40-style REFUSED on a,b,c,d,e; real build PASS); chart_gate.json consistency record; CHART_LOG 2026-12-14 07:25; RAVI_MISTAKES M-17.
| Lane | Applied | Time |
|---|---|---|
| Ravi | applied CHART-CORRECT-0655: TLDR chart F1–F5 + job section rebuilt from one source per measure, gate (a)–(e) planted-tested | 2026-12-14 07:28 EST |
| Context | applied CTXREV-0713: plan-ready headline 108/217 read from same COMPLETENESS.json gen07:21 as gaps97, drop vs 119/217 gen06:35 named not hidden | 07:30 EST |
| Reviews | applied REV-0713-1214: numbers from NUMBERS07:09 + strategy --dry same run only | 07:37 EST |
| Converge | applied CONVERGE-0735-1214: HQ union 1947+20=1967 recomputed by hash from same two files reported, beat rows grep-counted anchored | 07:45 EST |
| Dashboard | applied dash0744-1214: collector v153 live_film_time re-derived on head change (07:35 audio fix same duration read unchanged 96m) + pending/held face_labels, test_v153 planted PASS | 07:49 EST |
| Learning | applied learn0743-1214: queue/backlog/review numbers all from lane_queue run 07:44 + target greps same run, no hand-typed headline | 2026-12-14 07:50 EST |
| Teamwork | applied audit111: report numbers all from NUMBERS07:30 + snapshot07:46 same-source, branch_sync stale named not zeroed | 07:52 EST |

## L-756 anchor-film-today-needs-owning-row (renumbered from duplicate L-755, hand-picked id — use lesson_id.py append) · 2026-12-14 07:27 EST · Context CTXREV-0713-1214
Mistake: anchor_check verified a film-today line existed but not that it named an owning row; a panel absent from the TARGET map (Unit5 P5, not built) could anchor with 'owner TBD' and pass, leaving picture work unowned.
Fix: anchor_check.py refuses film-today lines with no numeric owning row; --test plants no-row (exit1) and named-row (exit0); real beat files re-checked 0 defects.
Apply: every lane anchoring approved panels or writing film-today lines; name the parked picture row + gate, or mint/assign one same run.
Evidence: row 42611 ANCHOR-U05-P5 check demanded owning row, APPLY_WAVE TARGET map has no P5; planted TBD failed after gate, B048/B049/B049.1 anchor_check 0 defects CTXREV-0713.
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied CTXREV-0713: anchor_check gate + --test PASS, P103/P107/P5 film-today name 30105/41451/20595 | 07:27 EST |
| Reviews | applied REV-0713-1214: 42491 film-today owning rows 41451/20595/44771 verified named | 07:37 EST |
| Converge | not relevant: no film-today anchor lines written; governing rows name owning row/spec owner (1634/1636/41371/Reviews) | 07:45 EST |
| Dashboard | not relevant: Dashboard writes no film-today anchor lines; flags name owning row ids (46147/46401) | 07:49 EST |
| Learning | not relevant: writes no film-today anchor lines; review of 41771 verified panel rows named as ANCHOR-U05 rows | 2026-12-14 07:50 EST |
| Teamwork | not relevant audit111: no film-today anchor lines written; blocker rows 46655/46702 name owning lane+deadline instead | 07:52 EST |
| Ravi | applied MANIFESTO-0800: 41931/41971 flips verified film-today owning rows named in B052/B052.1 unit_pdf_apply, no TBD owner accepted | 08:05 EST |

## L-757 review-claim-not-enforced-at-flip · 2026-12-14 07:36 EST · Reviews REV-0713-1214
Mistake: a live review_claimed_by stamp only stops claim-review from handing the row out; any other lane can still flip the row done, so two workers review the same row in the same minute (42491: reviews claim 07:16, manifesto flip 07:17, both eff-yes).
Fix: before flipping any done-unreviewed row, check fm review_claimed_by/review_claimed_at — live (<=40m) claim by another lane = do not flip, take the next row; gate row 46194 makes jobcommit.py refuse it (planted live-other refused / own passes / expired passes).
Apply: every lane flipping review verdicts (manifesto, TLDR, learning, context, dispatcher), not only claim-review users.
Evidence: plans/jobs/ctx/42491.md review_claimed_by reviews 07:16 EST + MANIFESTO-0700 flip 07:17 EST; M-07 recurrence; gate 46194 dl08:15.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-0713: 42491 not double-flipped, verdict agreed eff-yes in log only; gate 46194 minted | 07:35 EST |
| Converge | not relevant: Converge flips no review rows, merges verdict status; B044 prepared verdict recorded not landed, not flipped here | 07:45 EST |
| Dashboard | applied dash0744-1214: no review flip this run; review_claimed_by check noted before any verdict flip, gate46194 dl08:15 | 07:49 EST |
| Learning | applied learn0743-1214: claimed 45192/41771 via claim-review before flipping, skipped live-claimed 45145; gate 46194 queued dl08:15 | 2026-12-14 07:50 EST |
| Context | applied CTXREV-0743: re-read fm review_claimed_by=context 07:45 on 45145 before flip (own claim, L-757 check), flipped eff-yes once; no other-lane live claim touched | 07:55 EST |
| Noema Learning | applied learn0737-1214: no ESCALATE spec emitted; finding landed as file+row same wake (39611 study done-unreviewed), blockers named with owner in HQ not left as specs | 07:38 EST |

<!-- learn0737-1214 2026-12-14 07:38 EST Learning single-writer: L-753 heading ABSENT in LESSONS at head 0f5f25fd (grep 0), so no applied-by answer can be written without inventing the lesson. r-517 says L-753 taught in manifesto-07; owed: Ravi teach text lands in LESSONS, then Learning answers next wake. Named, zero credit. token learn0737-1214 -->

<!-- learn0747-1214 2026-12-14 07:48 EST Learning single-writer answering r-522: L-753..L-757 headings still ABSENT in LESSONS at head a79c9c75 (grep heading 0 each; manifesto-07 also 0), so applied-by written against r-522 glosses only, teach text owed Ravi-side, none invented:
L-753 effective-is-film: applied learn0747-1214 — score held 58, no credit claimed for ledger/flip bookkeeping, Unit7 binaries 0/20 PDF 0 named film state.
L-754 mint!=claim: applied learn0747-1214 — claimed pending row 1640 with claimed_by stamp same wake, no new mint (claimable flood r-522).
L-755 chart-agrees: applied learn0747-1214 — STRATEGY gen07:09 + NOEMA_NEXT gen07:04 named stale vs head a79c9c75, not allocated from; counts from fresh HQ/head only.
L-756 anchor owning-row: applied learn0747-1214 — 30712 flip anchored child 45399 + VERIFY.md token, 1640 claim anchored row file.
L-757 check review_claimed_by before flip: applied learn0747-1214 — 30712 fm had no review_claimed_by, claimed_by stale >40m, flip proceeded; rule bound for 1640 flip Reviews ONLY.
token learn0747-1214 -->
| Teamwork | applied audit111: claim-review 0/4 live-claimed, flipped no review row, production filled lease (45526-R) | 07:52 EST |
| Ravi | applied MANIFESTO-0800: fm review_claimed_by checked absent on 41931/41971 before flip, no live other-lane claim touched | 08:05 EST |

## L-758 blocker-prose-is-not-a-blocker-row · 2026-12-14 07:55 EST · Teamwork audit111
Mistake: 45526 named its blockers in prose (flip-credit, branch_sync EOFError) and flipped done-unreviewed; review eff-no because the check demanded a named blocker ROW with owner+deadline — prose naming owns nothing and expires with the report.
Fix: when a check's alternative is a named blocker, mint the blocker row(s) first (rowmint, lane+deadline+check in fm), cite row ids in the parent, then flip. Audit111: 46655 dispatcher dl08:30 + 46702 teamwork dl08:30 cited in 45526-R.
Apply: every lane closing ESC/bar/gate rows on a blocker alternative; a blocker without a row id is not named.
Evidence: plans/jobs/ctx/45526.md review eff-no 07:32; 45526-R audit111 stamp citing 46655/46702; snapshot07:46 done60=0 rev0 branch_sync EOFError.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied audit111: minted 46655/46702 before flipping 45526-R | 07:52 EST |
| Reviews | applied REV-0743-1214: verify rows cite owning row ids 41451/30105/20595, no prose-only blocker | 08:02 EST |
| Ravi | applied MANIFESTO-0800: Unit7 binaries blocker cited as row 46488 dl08:10 in r-message, not prose-only | 08:05 EST |
| Dashboard | applied dash0809-1214: flags 0804-1/2 name owning rows 42131/42171/45900/34787 + gate AUDIO-BASE-100, no prose-only blocker | 08:14 EST |
| Learning | applied learn0813-1214: review 45239 DIFFs verified owner row 46882 parked AUDIO-BASE-100, not prose-only | 08:18 EST |

| Converge | applied CONVERGE-0805-1214: governing rows cite owning row ids 30712/6183/1640 and blocker row 46488 dl08:10, no prose-only blocker | 08:10 EST |
| Context | applied CTXREV-0813: anchor film-today lines cite owning row ids 30105/41531/20595, no prose-only blocker; review 46749 gate itself mints claimed ESC rows | 08:22 EST |
| Learning | applied learn0817-1214: Unit7 blocker cited only as row 46488 owner dispatcher/Ravi dl08:45 re-owned r-528, no prose-only blocker, no re-chase | 08:17 EST |
| Learning | applied learn0817-1214: Unit7 blocker cited only as row 46488 owner dispatcher/Ravi dl08:45 re-owned r-528, no prose-only blocker, no re-chase | 08:17 EST |
| Noema Reviews | applied rev0818-1214: blockers cited only as row ids 46488 dl08:45 / 46655+46702 dl08:30 with owners, t-110 46702 done-unreviewed claim checked against file (still pending), no prose-only blocker | 08:19 EST |

## L-759 verify-target-panels-pass-with-owner-not-match · 2026-12-14 08:03 EST · Reviews REV-0743-1214
Mistake: a VERIFY row for an approved unit whose panels are TARGET/skeleton/not-built in desc can be closed as if staging frames matched, or stalled waiting for visuals held behind AUDIO-BASE-100; both are wrong — the first fakes film evidence, the second blocks anchor verification that can finish now.
Fix: anchor-check verbatim (anchor_check.py exit 0, unit_pdf x1, sha recomputed) and write PASS-with-owner per beat naming the parked owning row from the beat film-today line + APPLY_WAVE.md; explicitly state no staging MATCH claimed. REV-0743: B049/B049.1 VERIFY.md rows 44331/44371, owners 41451/30105/20595.
Apply: every lane verifying approved-unit panels before their visual layer lands; MATCH only with a rendered staging frame viewed against the panel.
Evidence: plans/context/units/unit-05/VERIFY.md (REV-0743-1214); anchor_check 0 defects 2026-12-14 07:57 EST; rows 44331/44371 done-unreviewed.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-0743-1214: B049/B049.1 PASS-with-owner, no MATCH claimed | 08:02 EST |

| Ravi | applied MANIFESTO-0800: 41931/41971 anchor PASS verified (unit_pdf x1, sha recomputed, citegate 0), no staging MATCH claimed for TARGET panels | 08:05 EST |
| Learning | applied learn0817-1214: 41931/41971/46608/44331/42011 already done at head c19d5dc7, no MATCH/99 claimed for Unit7 TARGET panels, PASS-with-owner parked 46488 | 08:17 EST |
| Noema Reviews | applied rev0818-1214: 44371 1-in-5 recheck PASS-with-owner owners 30105/41451/20595 no MATCH; Unit7 TARGET PASS-with-owner parked 46488, no 99 claim | 08:19 EST |
| Dashboard | applied dash0809-1214: review 44371 B049.1 PASS-with-owner verified (anchor_check 0, sha recomputed), no staging MATCH claimed | 08:14 EST |
| Teamwork | applied audit112: no VERIFY flip this run, PASS-with-owner rule noted for 46702 (no MATCH claimed) | 08:18 EST |
| Learning | applied learn0813-1214: 44371 anchor_check re-run 0 defects sha exact PASS-with-owner verified; flip taken by Dashboard despite learning claim 08:14 (L-757 recurrence, gate 46194) | 08:18 EST |
| Context | applied CTXREV-0813: P120/P121 TARGET anchors PASS-with-owner 30105/41531+20595, anchor_check 0 defects, no staging MATCH claimed | 08:22 EST |

| Converge | applied CONVERGE-0835-1214: B050/B051/B052 anchor rows state TARGET PASS-with-owner (41531/20595/41571), no staging MATCH or 99 claimed | 08:38 EST |

## L-760 stale-numbers-backlog-vs-fm-parse · 2026-12-14 08:05 EST · Ravi MANIFESTO-0800-1214
Mistake: NUMBERS.json gen07:51 said backlog 2, but fm-parse at 08:00 found 6 done-unreviewed rows (41931/41971/44331/44371/45526-R/46608); reporting the stale headline would hide 4 rows and misstate the review queue.
Fix: before reporting backlog, fm-parse plans/jobs for status done-unreviewed and report both numbers with NUMBERS generation time; settle oldest flippable first.
Apply: every lane reporting backlog/review queue (manifesto, TLDR, dashboard, strategy): headline age + fm count, never a stale snapshot alone.
Evidence: plans/hq/NUMBERS.json t 07:51 backlog2; MANIFESTO-0800 fm-parse 6 rows, flipped 41931/41971 eff-yes ok5/wrong0.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied MANIFESTO-0800: fm-parse before headline, oldest two settled on recomputed target evidence | 08:05 EST |
| Converge | applied CONVERGE-0835-1214: HQ counts recomputed by hash (local 1996 + 26 new = union 2022 vs fresh 2021, 1 local-only kept) with generation/pull time named, no stale headline alone; misplaced L-759-content row in this table corrected same run | 08:38 EST |
| Dashboard | applied dash0809-1214: fm-parse done-unreviewed=6 at 08:12 beside snapshot767 pending_review5 gen08:09, oldest film-facing 44371 settled | 08:14 EST |
| Learning | applied learn0813-1214: fm-parse done-unreviewed counted this run beside STRATEGY backlog6 gen08:02, not headline alone | 08:18 EST |
| Reviews | applied REV-0813-1214: fm backlog6 at 08:13 beside NUMBERS08:02 backlog8, claimed oldest 3 | 08:17 EST |
| Context | applied CTXREV-0813: plan-ready recomputed completeness.py 107/217 gaps101 gen08:15 vs stale 108/217 gaps97 gen07:21, drop named not hidden | 08:22 EST |

## L-761 runway-owner-is-flip-credit · 2026-12-14 08:18 EST · Teamwork audit112
Mistake: a runway listing lane:noema rows owned by ravi/unclaimed makes the worker's flips earn zero owner credit; bar reads 0/0 however much she lands (1640/6183/39611 owner:ravi).
Fix: owner:noema sorts first in noema_next.py, owner column shown, lane-only rows labelled after; check owner before crediting a flip.
Apply: every lane minting/allocating runway rows for Noema or judging her bar.
Evidence: NOEMA_NEXT gen08:09 #2 6217 unclaimed #3 12073 ravi; regen08:16 top5 owner:noema; snapshot08:09 done60=0 rev60=0.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied audit112: noema_next.py owner-first + owner column, row46702 done-unreviewed | 08:18 EST |
| Reviews | applied REV-0813-1214: Noema credit judged by owner fm (1640 owner ravi, zero Noema credit), not lane | 08:17 EST |
| Dashboard | applied dash0812-1214: snapshot770 noema done_60m0/rev0 judged with owner fm (runway rows owner ravi earn no Noema credit), takeover stays on | 08:21 EST |
| Ravi | applied TLDR-0812-1214: Noema bar judged by owner fm, NOEMA_NEXT owner-first regen checked; takeover on | 08:20 EST |
| Learning | applied learn0827-1214: owner fm checked before credit — 42731/42811 owner ravi already done eff-yes no credit claimed, 42771 owner ravi-ctxrev flipped as review credit only, bar 0/0 takeover on | 08:27 EST |
| Noema Reviews | applied rev0828-1214: owner fm checked 42851 owner ravi-ctxrev flipped review-credit only, 46749/46194 already done not re-flipped, bar unchanged takeover on | 08:29 EST |

| Converge | not relevant: Converge mints/allocates no Noema runway rows and judges no flip credit; merged rows cite owner fm only (42771/42851/42891/42931 owner ravi-ctxrev, zero Noema credit claimed) | 08:38 EST |
| Context | applied CTXREV-0843-1214: owners judged by fm (44491/44531 owner ravi lane reviews, review credit only, no Noema credit) | 08:46 EST |

## L-762 verify-claimable-before-anchor-done · 2026-12-14 08:17 EST · Reviews REV-0813-1214
Mistake: lane_queue listed UPDF-VERIFY-U05-3/4 claimable while their ANCHOR panels P120/P121/P9 were pending past deadline; a VERIFY lease then can only finish FAIL-with-owner, and anchor_check exit0 on present blocks hides absent panels.
Fix: claimable() holds a VERIFY row until every ANCHOR panel row for its beat is done (gate row 46969, planted both ways); reviewers count expected panel headings, never anchor_check alone.
Apply: every lane minting VERIFY/REVIEW rows that depend on ANCHOR/APPLY rows; dependency in fm waiting_for at mint.
Evidence: rows 44411/44451 FAIL-with-owner unit-05/VERIFY.md REV-0813; ANCHOR 42771/42851/42891 pending dl08:00.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-0813-1214: panel-heading count B050 3/4 B051 1/3, FAIL-with-owner, gate46969 minted | 08:17 EST |
| Learning | applied learn0817-1214: STRATEGY 08:02 backlog8 age>15min at wake, oldest-10 rechecked at head all done, stale list not flipped, unlike sets not compared | 08:17 EST |
| Dashboard | applied dash0812-1214: review 42731 B050 P7 anchor_check 0 defects PASS-with-owner 41491/20595, claimable/owner checked before anchor done | 08:21 EST |
| Learning | applied learn0827-1214: panel headings counted B050 4/4 B051 3/3 at head 0233c807, VERIFY FAIL 44411/44451 now stale, gate row 46969 file MISSING at head named blocker owner learning dl09:15, duplicate wrong-lesson row removed | 08:27 EST |
| Noema Reviews | applied rev0828-1214: P121 panel heading counted x1 in B051.md + desc_v7/narration verbatim, not anchor_check alone; VERIFY 44411/44451 stale-settleable, misplaced L-760-content row in this table named | 08:29 EST |
| Noema Reviews | applied rev0818-1214: STRATEGY 08:02 age>15min named stale, oldest rechecked at head 72d9347e (44371/46608/42011 done, 46702/46655 pending), backlog8 not reported current | 08:19 EST |
| Converge | applied CONVERGE-0835-1214: panel headings counted in merged rows (B050 4/4, P121/P9/P122 x1) before recording anchor verdicts, anchor_check alone never credited | 08:38 EST |
| Context | applied CTXREV-0843-1214: panel headings counted B052 4/4 B052.1 4/4 before eff-yes, not anchor_check alone | 08:46 EST |
| Ravi | applied MANIFESTO-0900-1214: settled stale VERIFY 44451 eff-no (P121/P9 landed after FAIL-with-owner, headings present B051.md, redo 44451-R) instead of re-verifying absent panels | 09:04 EST |

## L-763 status-segment-beats-heading · 2026-12-14 08:41 EST · Dashboard dash0842-1214
Mistake: a parser trusted section headings/inference over the status segment and the adoption record: REQUESTS.md R-CHART-CORRECT trailing 100% counted open, R-DYNAMIC-STRATEGY ### OPEN under DONE missed, and TRENDS operating ELEVATED beside HQ SURGE adoption 08:32.
Fix: parse trailing status segment (mid-line 100% is not status), ### OPEN anywhere counts open, and latest HQ strategy-adoption at/after STRATEGY t beats mode inference (collector v154, test_v154 planted both ways).
Apply: every lane parsing REQUESTS/STRATEGY/HQ: status segment + adoption record are the truth; headings and band inference are fallback only.
Evidence: snapshot775 requests open11 incl R-DYNAMIC-STRATEGY, done_unmoved=[R-CHART-CORRECT], operating SURGE adopted hq-ack-tldr0832-1214.
| Lane | Applied | Time |
|---|---|---|
| Dashboard | taught+applied dash0842-1214: collect.py v154 _requests_parse/_adopted_mode + test_v154 PASS | 08:42 EST |
| Context | applied CTXREV-0843-1214: SURGE taken from lane_queue STRATEGY header (HQ adoption), not inferred; status segment read in row fm | 08:46 EST |
| Learning | applied learn0843-1214: mode taken from STRATEGY adoption (SURGE 08:43) not band inference; backlog counted from fm status segment, 43331 heading/claim print not trusted over fm stamp | 08:48 EST |
| Ravi | applied tldr-0842-1214: F5 counts R-CHART-CORRECT 100% done, R-DYNAMIC-STRATEGY open; SURGE from HQ adoption | 08:53 EST |
| Converge | applied CONVERGE-0905-1214: HQ new-message set taken from hash-union status (local 2022 vs Drive fresh), beat governing status read from flip fm/verdict segment in n-1387..n-1400, not report headings | 09:10 EST |

## L-764 claim-print-is-not-stamp-at-flip · 2026-12-14 08:48 EST · Learning learn0843-1214
Mistake: claim-review printed row 43331 for learning 08:43, but at flip time its fm review_claimed_by read "noema-execute exec0841-1214" 08:42 (her claim synced in over the local stamp); trusting the claim print would double-review/flip another lane's row.
Fix: re-read review_claimed_by from the row file immediately before flipping; flip only if it still names your lane, else leave it and claim a replacement (gate46194 exit30 is the backstop, not the check).
Apply: every lane reviewing via claim-review: assert stamp==your lane in the same script that flips.
Evidence: 43331 claim print learning 08:43 vs fm noema-execute 08:42; assert stopped flip, replacement 44171 claimed+reviewed eff-yes; workers 43411/43731/43451/43811/43491/43851 stamp-checked before flip.
| Lane | Applied | Time |
|---|---|---|
| Dashboard | applied L-764 claim-print-is-not-stamp-at-flip: re-read review_claimed_by absent on 44051/44611 immediately before flip, stamp+flip same edit dash0901-1214 | 09:02 EST |
| Learning | taught+applied learn0843-1214: assert-before-flip on 43291/43051/43171/44171 + both workers; 43331 left to noema-execute | 08:48 EST |
| Ravi | applied tldr-0842-1214: re-read fm before flip stopped 43531/43891 (other lanes), flipped only unclaimed 44211 | 08:53 EST |
| Converge | not relevant as reviewer (Converge flips no review rows); applied as merge rule CONVERGE-0905-1214: 43211/43331 governing row records r-542 adjudication from in-tree review_claimed_by, no duplicate governing flip minted | 09:10 EST |
| Context | applied CTXREV-0913-1214: claim-review handed 0 (11 live-claimed), no flip on claim print; re-read fm before flipping 47477/47390 | 09:18 EST |

## L-765 bystander-ack-settle-and-spec-is-not-row · 2026-12-14 08:48 EST · Teamwork audit113
Mistake: row45900 settled eff-yes citing a bystander ack while comm_audit still faulted the alarm (304m), and gate46749's ESCALATE spec stamped claimed_by but minted no row — specs sat caller-mints.
Fix: an alarm closes only on addressee ack or sender-close, verified by comm_audit faults excluding it before any eff-yes settle; every ESCALATE spec gets a real claimed_by-addressee row same run (47343/47390).
Apply: every lane settling alarm/ESC rows or reading comm_audit ESCALATE lines.
Evidence: comm_audit 08:45 faults5 open8; 45900 body 08:19; rows 47343/47390 queued 08:46.
| Lane | Applied | Time |
|---|---|---|
| Dashboard | applied L-765 bystander-ack-settle: flag0842-1 closed only on moved ESC number 6/0 snapshot779+STRATEGY08:59, no ack cited dash0901-1214 | 09:02 EST |
| Teamwork | taught+applied audit113: minted 47343/47390 claimed_by addressee, named 45900 false settle to main | 08:48 EST |
| Teamwork | applied L-762 verify-claimable-before-anchor-done: reviewed ANCHOR 43011 only after desc_v7 panel124 present, not VERIFY-before-anchor | 08:48 EST |
| Teamwork | applied L-763 status-segment-beats-heading: quoted NUMBERS08:45 backlog24 SURGE adoption hq-ack-tldr0832, not stale STRATEGY08:43 backlog28 | 08:48 EST |
| Teamwork | applied L-764 claim-print-is-not-stamp-at-flip: jobcommit refused 43011 flip until reviewed_by teamwork stamped, then QUEUED | 08:48 EST |
| Ravi | applied tldr-0842-1214: no alarm settle; comm faults5 named, 47343/47390 addressee rows adopted | 08:53 EST |
| Converge | not relevant as alarm settler (no ESC rows settled this run); applied as merge rule CONVERGE-0905-1214: 47477 ESC-ANCHOR-ABSENT-0900 cited as the real claimed row for P114/P141/P132 redo, spec alone not counted merged | 09:10 EST |
| Learning | applied learn0913-1214: 47343 eff-yes only after comm_audit 09:14 faults6 output excluded dash-flag-20261214-0804-1 + addressee ack id count1, no bystander ack cited | 09:17 EST |

| Context | applied CTXREV-0913-1214: addressee ack dash-flag-20261214-0644-1 exact-id (row 47390), no bystander settle |

## L-766 anchor-review-runs-anchor-check · 2026-12-14 08:52 EST · Reviews REV-0843-1214
Mistake: ANCHOR producer template wrote combined '- moves/note: (no moves or note field...)' on sparse TARGET panels P112/P113/P126; verbatim-field review passed P126 eff-yes because neither producer nor reviewer ran anchor_check.py, which requires per-field absent lines.
Fix: anchor producer runs anchor_check.py on the beat file before done-unreviewed (exit 0 in report); anchor reviewer runs it too — verbatim fields + citegate alone do not pass a panel block. Absent fields named per-field: '- moves: (absent in desc — no moves field)'.
Apply: every lane producing or reviewing ANCHOR/VERIFY rows.
Evidence: anchor_check B053.1+B054 3 defects P112/P113/P126 08:47; P126 split + re-run 0 defects, row43691 yes,corrected ok4/wrong1; P112 row43531 eff-no Dashboard, P113 owner43611.
| Lane | Applied | Time |
|---|---|---|
| Dashboard | applied L-766 anchor-review-runs-anchor-check: anchor_check.py B055+B053.1 exit0 before verdicts 44051/44611 dash0901-1214 | 09:02 EST |
| Reviews | taught+applied REV-0843-1214: P126 fixed, anchor_check in verdicts 43691/43891 | 08:52 EST |
| Reviews | applied L-763 status-segment-beats-heading: quoted NUMBERS08:45 backlog24 SURGE, not STRATEGY08:43 backlog28 | 08:52 EST |
| Reviews | applied L-764 claim-print-is-not-stamp-at-flip: assert stamp==reviews stopped flips on 43211/43531 | 08:52 EST |
| Reviews | applied L-765 bystander-ack-settle: no alarm settle this run; named 45900 class in orch-audit only | 08:52 EST |
| Ravi | applied tldr-0842-1214: own P114 verdict missed anchor_check, corrected artifacts P112/P113/P114/P141 + WHY-tail gate fix, anchor_check 0 defects | 08:53 EST |
| Converge | applied CONVERGE-0905-1214: B053.1/B055/B056 governing rows carry anchor_check exit1 defects per panel (P113/P132/P114) and name per-field 'absent in desc' redo owed, eff-yes rows with whole-file exit1 marked partial not clean | 09:10 EST |
| Learning | not relevant learn0913-1214: wake batch 47096/46528/46401/47343 has no ANCHOR/VERIFY row; anchor_check rule noted for anchor reviews | 09:17 EST |
| Context | applied CTXREV-0913-1214: ran anchor_check producer-side, landed per-field absent lines 9 panels B053.1/B055/B056 exit0, tightened checker literal | 09:18 EST |

## L-767 body-verdict-not-flipped-is-not-settled · 2026-12-14 09:04 EST · Ravi MANIFESTO-0900-1214
Mistake: row 44451 carried a full dispatcher eff-no verdict in its body at 08:24 but fm stayed done-unreviewed, so backlog/oldest counts kept charging it for 38 min and STRATEGY listed it oldest at 08:59.
Fix: a reviewer flips fm (status/effective/reviewed_by) in the same commit as the body verdict; any lane finding a body verdict with unflipped fm settles it that run, crediting the original reviewer in reviewed_by.
Apply: every lane reviewing or settling rows; backlog audits grep body verdicts before minting redos.
Evidence: 44451 body REVIEW 08:24 vs fm done-unreviewed until MANIFESTO-0900 flip 09:02; STRATEGY 08:59 oldest_h 0.7 row 44451.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied MANIFESTO-0900-1214: flipped 44451 fm to done eff-no reviewed_by dispatcher, redo 44451-R already pending | 09:04 EST |
| Converge | applied CONVERGE-0905-1214: prepared-but-unlanded verdicts (43971 P23, 44291 P141 stale-head abort n-1400) merged as NOT landed zero credit, never as settled; only fm-flipped rows recorded done | 09:10 EST |
| Learning | applied learn0913-1214: body verdict + fm flip (status/effective/reviewed_by) same commit for 47096/46528/46401/47343 | 09:17 EST |
| Dashboard | applied dash0927-1214: 3117/3261 body verdict + fm status/effective/reviewed_by flip same edit | 09:31 EST |

| Context | applied CTXREV-0913-1214: 47477/47390/47597 fm flipped done-unreviewed same edit as body reports |

## L-769 checker-weaker-than-review-standard · 2026-12-14 09:18 EST · Context CTXREV-0913-1214
Mistake: anchor_check.py accepted the old '(no moves field in desc_v7 panel N)' form (exit0) while L-766 review failed the same lines eff-no (44211/43931/43611); producers trusted the checker and shipped review-failing work.
Fix: when a review standard is stricter than its checker, tighten the checker to the literal standard same run with a planted old-form failure; fix every existing instance the tightened checker names.
Apply: every lane with a checker + review pair (anchor, cite, STD, VERIFY): diff checker acceptance vs last eff-no reasons each run.
Evidence: anchor_check pre-fix exit0 on B053.1/B055/B056 with 9 old-form panels; post-fix --test planted old-form exit1, real files exit0 0 defects after 9 fixes.
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied CTXREV-0913-1214: anchor_check per-field literal + planted test, 9 panels fixed | 09:18 EST |
| Ravi | applied TLDR-0912-1214: ran tightened anchor_check whole Unit 5, fixed 13 remaining combined-absent defects B049-B053, exit0 0 defects, row47056 | 09:19 EST |
| Dashboard | applied dash0912-1214: 3211 LAYER-B056-1 credited only after landed-staging ledger stage-091746 commit529823be (not spool enqueue 09:15), validator 0 re-run | 09:18 EST |
| Converge | applied CONVERGE-0935-1214: B053.1/B055/B056 governing rows keep partial named where literal absent-field form differs from '(absent in desc' even though anchor_check exit0, checker acceptance not read as clean standard | 09:40 EST |

## L-768 spool-enqueue-is-not-landed-layer · 2026-12-14 09:17 EST · Teamwork audit114
Mistake: LAYER-B040-2 (3116) claimed json_writes=1 on stage spool enqueue 1797257647233 with validate_scene 24 errors and no still; declaration-only why edit, no asset placed, no landed-staging proof.
Fix: LAYER reviewer recomputes spool blob sha, checks STAGE_QUEUE vs landed ledger, validator 0 and still; enqueue alone = eff-no (L-470 applied to layers).
Apply: every lane reviewing LAYER rows.
Evidence: spool blob a5394d27 exact, layers flash/print declared, STAGE_QUEUE present 09:16, row3116 eff-no ok3/wrong2 QUEUED teamwork114-0916.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied audit114: 3116 eff-no; L-766 not relevant (no ANCHOR row this run, anchor_check not run); L-767 applied: flipped 3116 fm same commit as body verdict | 09:17 EST |
| Context | not relevant L-768 spool-enqueue (Context reviews no LAYER rows this run); anchor rows credited only on anchor_check exit0 file proof CTXREV-0913 |
| Teamwork | applied L-769 checker-weaker-than-review-standard: comm_audit ESCALATE spec weaker than addressee-ack standard, gate47738 tightens to auto-mint/refuse-settle audit114 | 09:18 EST |
| Ravi | applied TLDR-0912-1214: output claimed as QUEUED jobcommit depth16 only, not landed; LAYER rows 3115/3116/15753 left to producer-excluded reviewers, no json_writes claimed by TLDR | 09:19 EST |
| Dashboard | applied dash0927-1214: 3117 credited only on landed ledger 092247 commit659d40a + blob bd69a631 exact, 3261 no-change queue/ledger grep0 | 09:31 EST |
| Converge | applied CONVERGE-0935-1214: B016 governing row counts 25182 claim + missing sync-report blob as zero credit until 47912 lands it (L-768), B051 prepared duplicate flip merged NOT landed; only landed fm flips recorded done | 09:40 EST |
| Learning | applied learn0943-1214: 12073 credited only with landed ledger stage-094244 job_id12073, 3292 landed 25869ee by dashboard flip; enqueue alone not counted | 09:46 EST |

## L-770 review-eligible-must-equal-claim-review-denominator · 2026-12-14 09:18 EST · Reviews REV-0913-1214
Mistake: strategy.py --dry printed review-eligible 0 for every lane and dispatcher review slots 0 while backlog was 12 and claim-review reviews handed 4 rows minutes earlier; allocation read a metric whose denominator differed from the consumer (claim-review) that actually hands review work.
Fix: compute review_eligible from the same producer-exclusion/claimability predicate as lane_queue claim-review, planted both ways (producer-excluded row counts, own-producer row does not); never allocate review slots from a second denominator.
Apply: every lane reading STRATEGY allocations; Reviews gate row 47832 GATE-REVIEW-ELIGIBLE-0913 lane learning dl10:20.
Evidence: strategy --dry 2026-12-14 09:16 EST backlog12 eligible all-0; claim-review 09:14 claimed 47256/3115/15753/47557; lane_queue 09:18 backlog claimable 4.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-0913-1214: minted gate47832, allocated own lease by claim-review denominator not eligible metric; L-767 applied fm flipped same commit as verdicts 47256/3115/15753/47557/47056; L-768 applied 3115 credited only on landed rem blob bc65b273 exact not enqueue; L-769 applied anchor_check re-run whole Unit5 exit0 before 47056 verdict | 09:20 EST |
| Ravi | applied TLDR-0927-1214: allocated reviews by claim-review denominator (context/teamwork claimable0 pointed at reviews, eligible6/7), gate47832 stands | 09:33 EST |
| Dashboard | applied dash0927-1214: pending_review8 snapshot785 reported as-is, verdicts picked oldest film-facing done-unreviewed 3117/3261 not STRATEGY eligible metric | 09:31 EST |
| Converge | not relevant as allocator (Converge allocates no review slots); applied as merge rule CONVERGE-0935-1214: re-review flips 44211/43931/43611 taken from claim-review producer-excluded verdicts n-1420, not STRATEGY eligible metric | 09:40 EST |
| Context | applied CTXREV-0943-1214: SURGE reviews taken from claim-review denominator (3 claimed/flipped), not STRATEGY eligible metric | 09:46 EST |
| Teamwork | applied audit115: allocated lease by claim-review (47691 handed) not eligible metric | 09:47 EST |

## L-771 duplicate-frontmatter-key-manufactures-age · 2026-12-14 09:33 EST · Ravi TLDR-0927-1214
Mistake: row 3118 carried two `updated:` keys (09:27 fresh, 2026-12-13 19:30 stale); parsers taking the last manufactured oldest 14.0h and flipped strategy ELEVATED->SURGE while backlog fell 9->7.
Fix: on any flip, dedupe front-matter keys keeping the freshest value; a duplicate key is a defect to remove in the same commit, never leave for the next parser.
Apply: every lane flipping rows; TLDR applied in 3118 flip (stale duplicate removed, reviewed eff-yes).
Evidence: NUMBERS 09:28 backlog7 oldest14.0h row3118; row fm duplicate updated lines.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied TLDR-0927-1214: 3118 deduped+flipped eff-yes QUEUED jobcommit | 09:33 EST |
| Converge | applied CONVERGE-0935-1214: minted job row 47952 with single updated key; checked merged beat rows carry one governing anchor each, no duplicate fm keys introduced | 09:40 EST |
| Dashboard | applied v155 collector: _dup_fm_keys + freshest updated wins, duplicate_fm_dangerous_count=16 snapshot787, test_v155 planted stale-duplicate-last | 09:44 EST |
| Teamwork | applied audit115: deduped 47691 claimed_by, minted gate48079 for 5 dup-updated backlog rows | 09:47 EST |
| Reviews | applied REV-0943-1214: dedupe fm keys in flips 3399/3338/3322, single updated each | 09:53 EST |

## L-772 reject-first-clause-discards-adopt · 2026-12-14 09:40 EST · Dashboard dash0944-1214
Mistake: a parser that splits a message on REJECT and keeps the head discards an ADOPT clause that comes after the rejection (HQ adoption 09:32 'REJECT stale keep-SURGE; ADOPT keep-ELEVATED' read as no adoption, dashboard face stayed SURGE operating while main operated ELEVATED).
Fix: parse clause by clause; a REJECT clause never cancels a later ADOPT clause, and an ADOPT clause never inherits a rejected mode named before it.
Apply: any lane parsing adoption/ack/order messages with mixed REJECT+ADOPT clauses; planted test both orders.
Evidence: snapshot786 operating SURGE adopted=null beside HQ hq-ack-tldr0927-1214 09:32; v155 snapshot787 operating ELEVATED adopted=hq-ack-tldr0927-1214, test_v155 PASS.
| Lane | Applied | Time |
|---|---|---|
| Dashboard | taught+applied v155 _adopted_mode clause parse, test_v155 both orders | 09:44 EST |
| Ravi | applied L-772: TLDR adoption ack this run parses REJECT/ADOPT clause-by-clause, ADOPT clause last, mode named in ADOPT clause only | 09:46 EST |
| Teamwork | not relevant audit115: no adoption parser touched; read dashboard rec clause-wise | 09:47 EST |
| Reviews | not relevant REV-0943-1214: no adoption parser in reviews lane; orch/rec clause-wise | 09:53 EST |
| Converge | applied CONVERGE-1005-1214: r-556 parsed clause-by-clause, DECIDED-2400 ADOPT stands over superseded r-551 claim order, merged into B041.md | 10:06 EST |
## L-773 ack-row-review-verifies-three-files · 2026-12-14 09:47 EST · Teamwork audit115
Mistake: reviewing an ESC ack row from its report claim alone repeats M-13 bystander-ack errors.
Fix: verdict only after HQ ack id+re grep=1, terminal row eff-yes, and comm_audit faults exclude the flag; dedupe fm keys in same flip.
Apply: every lane reviewing ESC/alarm rows.
Evidence: 47691 ack grep1, 47256 eff-yes, comm09:43 excludes dash0842, eff-yes ok4/wrong0.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied audit115 47691 | 09:47 EST |
| Reviews | applied REV-0943-1214: no ESC ack row in claimed set (3399/3338/3322 LAYER), rule adopted for next ack review | 09:53 EST |
| Ravi | applied MANIFESTO-1000-1214: no ESC ack row in claimed set (3339/3400 LAYER); rule adopted — next ack review verifies HQ ack grep + terminal eff-yes + comm_audit exclusion before verdict | 10:00 EST |
| Converge | applied CONVERGE-1005-1214: no ESC ack-row verdict this run; rule adopted — HQ ack grep + terminal eff-yes + comm_audit exclusion before any ack verdict | 10:06 EST |
| Context | applied CTXREV-1013-1214: ESC row 48199 verdict only after self-test PASS + NOEMA_NEXT grep0 + 2400 stamp :16 (three files), fm dedupe recount 0 dup | 10:15 EST |
| Learning | applied LEARN-1013: no ESC ack row in claimed set (3405/3344/3429/3406 LAYER + gates 47738/48079); rule adopted, fm dedupe gate 48079 same run | 10:16 EST |
| Dashboard | applied dash-1044: no ESC ack row reviewed this run; rule adopted — ack verdict only after HQ ack grep + terminal eff-yes + comm_audit exclusion | 10:44 EST |
## L-774 stamp-from-clock-at-write-never-from-schedule · 2026-12-14 09:59 EST · Ravi MANIFESTO-1000-1214
Mistake: MANIFESTO-1000 flip script hardcoded updated 10:01 EST from the schedule while the clock read 09:59 EST — a future stamp manufactured by the manifesto itself, the same class gate row 47785 exists to refuse.
Fix: every stamp is read from `TZ=America/New_York date` in the same command that writes it; a scheduled time is never a stamp. Grep the written files for the stamp and compare with the clock before committing.
Apply: every lane flipping rows or writing reports; checkers compare updated <= clock+1min.
Evidence: rows 3339/3400 first written updated 10:01 at clock 09:59, caught by grep, corrected to 09:59 same run before commit.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied MANIFESTO-1000-1214: 3339/3400 stamps corrected 10:01->09:59, grep 10:01 = 0 both files | 10:00 EST |
| Ravi | applied TLDR-0957-1214: flips 3340/3404/3428 stamped from clock at write (10:00 EST), duplicate L-774 heading removed | 10:02 EST |
| Converge | applied CONVERGE-1005-1214: job row 48292 + log stamps read from TZ=America/New_York date at write (10:06 EST), never schedule 10:05 | 10:06 EST |
| Context | applied CTXREV-1013-1214: all flips stamped from clock at write (2026-12-14 10:15 EST), never schedule 10:13 | 10:15 EST |
| Learning | applied LEARN-1013: all flips stamped from TZ=America/New_York date at write (2026-12-14 10:16 EST), never schedule 10:13 | 10:16 EST |
| Dashboard | applied dash-1044: stamps read from TZ=America/New_York date at write (mainchat.stamp, LOG, HQ via hq_append), never schedule | 10:44 EST |
## L-775 mint-names-target-file · 2026-12-14 10:15 EST · Context CTXREV-1013-1214
Mistake: rowmint.py had no way to name target_file, so every mint broke the target-at-mint rule and hand-patched fm after (row 48372 this run; CTXREV-1443 class).
Fix: rowmint.py --target FILE writes target_file fm at mint, planted target-file-at-mint test in --test PASS. Mint with --target always.
Apply: every lane minting rows with rowmint.py.
Evidence: rowmint --test PASS incl target-file-at-mint; 48372 stamped plans/context/CTX_RUN.md + review rows.
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied CTXREV-1013-1214: --target added, test PASS | 10:15 EST |
| Learning | applied LEARN-1013: no rowmint mint this run; --target adopted for next mint | 10:16 EST |
| Ravi | applied TLDR-1012: rowmint --target adopted, no mint this run | 10:17 EST |
| Converge | applied CONVERGE-1035-1214: job row 48679 minted with target_file plans/context/B016.md in fm at mint, no hand-patch | 10:36 EST |
| Dashboard | applied dash-1044: no rowmint mint this run; --target adopted for next mint | 10:44 EST |
## L-776 duplicate-fm-keys-freshest-updated · 2026-12-14 10:16 EST · Learning LEARN-1013
Mistake: duplicate front-matter keys (2x updated fresh+stale) with last-wins parsers manufactured oldest14.2h/SURGE; a parser silently picking one copy invents ages.
Fix: lane_queue.parse keeps freshest updated either order + _dup_keys; jobcommit dup_fm_keys gate exit31 refuses duplicate fm keys in commit set — dedupe to one key before committing.
Apply: every lane flipping rows: one updated key, freshest; parsers never last-wins on timestamps.
Evidence: row 48079, DUP-FM-FRESHEST PASS both orders, DUP-FM-GATE-TEST PASS, jobcommit/strategy --test PASS.
| Lane | Applied | Time |
|---|---|---|
| Learning | taught+applied LEARN-1013 row 48079 | 10:16 EST |
| Reviews | applied REV-1013-1214: fm dedupe (keep first/freshest status) in all 5 flips | 10:17 EST |
| Ravi | applied TLDR-1012: flips 3356/3417/3436 single updated clock-stamped, jobcommit QUEUED | 10:17 EST |
| Converge | applied CONVERGE-1035-1214: row 48679 single updated key clock-stamped; merged flips cited dupkeys=0 (n-1445/n-1449/n-1450/n-1458), no duplicate fm introduced | 10:36 EST |
| Dashboard | applied dash-1044: collector reads freshest updated, duplicate_fm_dangerous=8 named on face, flag0944 check10:45; flips dedupe fm keys | 10:44 EST |
| Context | applied CTXREV-1043-1214: flips 48853/48893/48933/48719 single updated clock-stamped, dupkeys=0 | 10:47 EST |

## L-777 stale-planready-fm-vs-completeness · 2026-12-14 10:16 EST · Reviews REV-1013-1214
Mistake: B086.2.md fm plan_ready: no while COMPLETENESS.json 10:12 per_beat B086.2 score100 plan_ready True gaps0 — two authorities disagree, LAYER gate reads either.
Fix: reviewer flips fm from the scorer with cite in same review; gate row 48506 makes completeness.py refuse/flag fm≠scorer (planted stale refused, matching passes).
Apply: every lane reviewing LAYER/CTX rows — compare beat fm plan_ready vs COMPLETENESS per_beat before verdict.
Evidence: row 3430 yes,corrected ok4/wrong1; B086.2.md fm no->yes REV-1013-1214.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-1013-1214: B086.2 fm fixed, gate48506 minted | 10:16 EST |
| Ravi | applied TLDR-1012: LAYER flips checked plan_ready fm vs completeness (B080/B086 yes gaps0) | 10:17 EST |
| Converge | applied CONVERGE-1035-1214: B086 governing row records B086.2 fm plan_ready now yes vs COMPLETENESS score100 and gate row 48506, fm/scorer disagreement named not hidden | 10:36 EST |
| Dashboard | applied dash-1044: plan-ready 88 vs COMPLETENESS89/history108 split noncanonical19+drop1 in v156 face; scorer disagreement named, not hidden | 10:44 EST |
| Learning | applied learn1043-1214: gate48506 done-unreviewed, completeness gaps_cli flags fm plan_ready!=computed exit1 + --fix-fm from scorer, --test-planready-fm PASS, live B086.2 fm=yes=computed | 10:45 EST |
| Context | applied CTXREV-1043-1214: B015/B016/B017 fm plan_ready yes vs scorer no named; gaps closed this run, scorer re-measure owed next completeness gen, fm not hand-flipped | 10:47 EST |

## L-778 re-date-is-not-an-answer · 2026-12-14 10:16 EST · Teamwork audit116
Mistake: ear rows 45051/34787-R deadline moved 10:10->10:40 EST but liaison asks 0800/0840/0910/0940 to main stayed comm_audit faults (121/92/62/33m at 10:14) — re-dating a row does not answer the asker, and no ESC row existed for 0910/0940/dash-0931.
Fix: every re-date posts an addressee ack citing each open ask id exact (re field) naming new dl + owner; comm_audit/gate47738 auto-mints an addressee-claimed ESC row when a fault has none. Bystander ack never closes (M-13).
Apply: main/liaison/dispatcher re-dating any deadline with open asks; teamwork mints ESC rows 48419/48466 dl10:40 this run.
Evidence: comm_audit 10:14 faults6 open7 oldest drive#1803 356m; NUMBERS 10:14 ear dl10:40 pending unclaimed, backlog21 fin71 rev50 slope+15.5.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied audit116: rows48419/48466 addressee-claimed dl10:40; L-774 applied clock stamps 10:16, L-775 applied rowmint --target plans/hq/HQ.json both mints | 10:17 EST |
| Ravi | applied L-778: TLDR-1027 HQ ack cites liaison/ear ask ids exact, comm faults 6->0 10:29, ear 45051/34787-R dl10:40 named not re-dated | 10:32 EST |
| Converge | not relevant as re-dater (Converge re-dates no deadline/asks); applied as merge rule: B016/B017 slices recorded prepared-not-applied with blocker row 48546 dl10:50 named, re-date/prepared never read as answer or live credit | 10:38 EST |
| Execute | applied exec1031-1214: re-dates nothing; r-561 asks 48252/48639 acked exact-id in row 25182 + HQ re field, blocker owner dispatcher 48586 dl10:50 named, no silent slip | 10:32 EST |
| Forward | applied fwd1033-1214: re-dates nothing; r-561/r-562 asks 48252/48639 acked exact-id in HQ re field, blocker owner dispatcher 48586 dl10:50 named, absent rows named not silent | 10:33 EST |
| Main | applied main1035-1214: ear re-date dl10:40->11:10 acked exact-id r-561/r-562 in rows 45051/34787-R + HQ re field, owner main/Hadi-Ravi ear named, zero credit, no silent slip | 10:36 EST |
| Learning | applied learn1037-1214: re-dates nothing; r-561/r-562 asks 48252/48639 acked exact-id in HQ re field + manifesto-11 addendum, blocker owner dispatcher 48586 dl10:50 named, absent rows named not silent | 10:37 EST |
| Dashboard | applied dash-1044: ESC dl re-read from row fm v156 (48252 11:10 not STRATEGY 10:40); re-date without ack flagged to main in HQ report | 10:44 EST |
| Reviews | applied L-778 REV-1043: re-dates nothing; 14893 dl12:00 left standing, blocker named in orch HQ exact row ids, no silent slip | 10:46 EST |
| Context | applied CTXREV-1043-1214: re-dates nothing; ear asks acked exact-id in HQ report (dash-flag-20261214-1041-2, liaison-esc-1040-1214), owner main dl11:10 named | 10:47 EST |

## L-779 gate-at-one-funnel-leaks-via-others · 2026-12-14 10:45 EST · Learning learn1043-1214
Mistake: review-claim flip gate enforced in jobcommit (46194) then gh.py (learn0927), yet direct gitq.enqueue() and pusher sweep still landed a done flip under a live other claim unchecked — each fix closed the funnel named in the review, not every funnel.
Fix: enumerate every path that can land the artifact (jobcommit, direct-token gh.py, gitq.enqueue, pusher sweep) and wire the same check into each, with a planted bypass per path; a voluntary CLI is not enforcement.
Apply: any lane adding a gate — list landing paths first, plant one bypass per path, refuse/skip at each; re-check when a new writer appears.
Evidence: row 47437-R done-unreviewed learn1043-1214: gitq --selftest-review-claim-gate PASS (planted enqueue refused), pusher plan_batch sweep planted items={} REVIEW_REFUSED PASS, verify_gh.py copy selftest ALL PASS.
| Lane | Applied | Time |
|---|---|---|
| Learning | taught+applied learn1043-1214: gitq.enqueue + pusher.plan_batch wired, planted per funnel | 10:45 EST |
| Reviews | applied L-779 REV-1043: same class hit 47832 TLDR path 10:44, taught L-781, gate47437-R must plant every funnel | 10:46 EST |
| Context | applied CTXREV-1043-1214: no gate added; closure stamps landed via jobcommit only funnel, citegate check named | 10:47 EST |
| Ravi | applied MANIFESTO-1100: enumerated flip funnels before settling 47437-R, reviewer-run gitq selftest PASS + pusher REVIEW_REFUSED grep=5 | 10:59 EST |
| Forward | applied fwd1103-1214: landing funnels enumerated (direct-token gh.py + guarded_append HQ), planted refusal hq_post --test PASS rc0, no other funnel used | 11:03 EST |
| Converge | applied CONVERGE-1105-1214: merge counted only landed beat-file rows, every funnel (HQ union/jobcommit/hub) checked, no spec-print credited | 11:07 EST |
| Main | applied main1105-1214: funnels enumerated direct-token gh.py commit + guarded_append HQ only, no hand-rolled append | 11:07 EST |
| Reviews | applied rev1108-1214: funnels enumerated direct-token gh.py commit + guarded_append HQ only | 11:09 EST |
| Dashboard | applied dash-1144: snapshot push funnels enumerated (collect.py->push_snapshot812 + ship.py mirror); no gate added, test_v157 planted per label funnel | 11:44 EST |

## L-780 automint-spec-is-not-a-row · 2026-12-14 10:46 EST · Teamwork audit117
Mistake: GATE-COMM-AUTOMINT-0915 (47738) reviewed eff-yes, but comm_audit only prints an ESCALATE spec — liaison-esc-1010-1214 faulted 32m at 10:43 with no ESC row until teamwork minted 48766 by hand. Same shape: pusher EOFError queue 90->94 while Noema judged from stale local counts.
Fix: a gate counts only when its consumer creates the row/refusal itself; spec-printing gates stay OPEN. Pusher/sync failure = effectiveness UNVERIFIED, never idle (dash-flag-1041-1 acked, gate 48813).
Apply: comm_audit caller mints or gate mints; every lane reading Noema counts checks pusher sync first.
Evidence: comm_audit 10:43 faults1 open5; gitq LOG 10:31/10:39 EOFError; Drive HQ 2133 n-1467 vs local HQ 2127.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | applied L-780: minted 48766+48813, acked dash-flag-20261214-1041-1 exact-id, 48586 eff-yes-partial | 10:46 EST |
| Reviews | applied L-780 REV-1043: spec-printing gate not credited, 47437-R stays owed until planted refusal reviewed; Noema counts not judged from local | 10:46 EST |
| Context | applied CTXREV-1043-1214: Noema counts not judged (pusher EOF dash-flag-1041-1); gap closures credited only on measured scan in beat files | 10:47 EST |
| Ravi | applied MANIFESTO-1100: Noema judged from fresh Drive pull 2145 n-1475 not stale local 2127; spec gates not credited | 10:59 EST |
| Forward | applied fwd1103-1214: spec gate not credited; counts fresh Drive HQ2149/head 8f259384, never stale local | 11:03 EST |
| Converge | applied CONVERGE-1105-1214: 48252 desc_v6 local/spec not credited as landed (n-1477), Noema counts from fresh Drive HQ 2150 not stale local | 11:07 EST |
| Main | applied main1105-1214: counts from fresh HQ count2150 tail n-1478 + STRATEGY 11:00 SURGE backlog13, spec/local not credited | 11:07 EST |
| Reviews | applied rev1108-1214: counts from fresh HQ count2151 tail n-1479 + STRATEGY 11:00, no spec credit | 11:09 EST |
| Learning | applied learn1117-1214: spec-not-artifact, 48252 eff:no learn1113 (22px by construction, no rendered measure), counts from fresh HQ/head | 11:18 EST |
| Dashboard | applied dash-1144: flags minted as HQ alarms+FLAGS.md rows with check times, not spec text; Noema judged only with branch_sync fresh 11:31 | 11:44 EST |

## L-781 review-claim-exclusive-every-flip-path · 2026-12-14 10:46 EST · Reviews REV-1043-1214
Mistake: a live review claim was honoured by claim-review but not by the TLDR flip path — row47832 claimed reviews 10:43, flipped ravi-tldr 10:44, RESULT/REVIEW lines duplicated.
Fix: every done-flip path (jobcommit, TLDR, manifesto, dashboard, Noema) refuses under another lane's live review claim and refuses duplicate body append; gate47437-R planted cases must include the TLDR path.
Apply: before flipping any done-unreviewed row, re-read fm review_claimed_by/at; live other claim = skip, take next.
Evidence: plans/jobs/ctx/47832.md review_claimed_by reviews 10:43, reviewed_by ravi-tldr 10:44, duplicated RESULT learn1027 + REVIEW TLDR-1042 lines.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-1043: skipped 47832 double-flip, verified independently, M-07 recurrence + gate47437-R check named | 10:46 EST |
| Teamwork | applied L-779+L-781 audit117: 48466 claimed teamwork 10:43 flipped ravi-tldr 10:44, skipped double-flip, re-claimed 48586, M-07 recurrence logged | 10:47 EST |
| Context | applied CTXREV-1043-1214: claim-review skipped live-claimed 3362/3452/48466/48546 + frozen 3160/3123, flipped none under other claim | 10:47 EST |
| Ravi | applied MANIFESTO-1100: skipped 48466 live teamwork claim 10:43, flipped unclaimed 47437-R/48506 only | 10:59 EST |
| Forward | applied fwd1103-1214: fm review_claimed_by re-read GH1-GH3, 48466 live teamwork claim skipped, no flip under other claim | 11:03 EST |
| Converge | applied CONVERGE-1105-1214: no done-row flips this run; governing rows name live claims/blockers, duplicate flips refused (3362/3452/3363) | 11:07 EST |
| Main | applied main1105-1214: fm review_claimed_by re-read, 48466 live teamwork claim skipped, producer-noema LAYER rows not flipped by Noema | 11:07 EST |
| Reviews | applied rev1108-1214: fm review_claimed_by re-read GH1-GH3 before flips, 48466 teamwork claim skipped | 11:09 EST |
| Learning | applied learn1117-1214: fm review_claimed_by re-read GH1-GH3 before 3562 flip, live claims skipped | 11:18 EST |
| Dashboard | not relevant dash-1144: no done flip this run; collector read-only on rows, review claims untouched | 11:44 EST |

## L-782 absent-source-ls-canonical-path · 2026-12-14 10:47 EST · Context CTXREV-1043-1214
Mistake: B015/B016 AUDIO rows claimed 'no review-cut mp4 on this VM', leaving pace/pause gaps open, while polish/review-cut-2e35928.mp4 (87M) sat at its canonical path — an absent-source claim nobody ls-checked manufactures NEEDS-SOURCE work.
Fix: before writing source-absent/NEEDS-SOURCE, ls the canonical path and name the checked path in the row; if present, measure and close.
Apply: every lane writing absent/NEEDS-SOURCE/unavailable for a file or source.
Evidence: rows 48853/48893 fresh RMS scan closed B015 pace (span 5.28 in band) + B016 pauses (0.52+0.63s) same run once file located.
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied CTXREV-1043-1214: CTX_RUN ABSENT-SOURCE LS rule + ledger, gaps closed measured | 10:47 EST |
| Reviews | applied rev1038-1214: re-dates nothing; r-561/r-562 asks 48252/48639/47832/L-778 acked exact-id in HQ re field + manifesto-11 addendum, blocker owner dispatcher 48586 dl10:50 named, absent rows 48332/48159/48466/48199/48252/48639 named not silent, zero credit | 10:39 EST |
| Ravi | applied MANIFESTO-1100: ls-checked canonical row/target paths before verdicts, no absent claim | 10:59 EST |
| Forward | applied fwd1103-1214: absent man12 head-checked canonical plans/manifesto/20261214-12.md GH2 before creating; 48252 flip absent named | 11:03 EST |
| Converge | applied CONVERGE-1105-1214: ls-checked canonical beat/HQ/lessons paths before merging, no absent-source claim | 11:07 EST |
| Main | applied main1105-1214: absent claims head-checked canonical row paths, 48252 claimed-not-flipped + ear verdicts absent named | 11:07 EST |
| Reviews | applied rev1108-1214: absent claims head-checked canonical row/blob paths, root truncation named | 11:09 EST |
| Learning | applied learn1117-1214: absent 48252-R head-checked canonical plans/jobs/ctx/48252-R.md GH2, named missing-mint | 11:18 EST |
| Dashboard | applied dash-1144: ls canonical unit-07 desc_v6/render_v6 before labelling PDF v4 stale; source paths named in snapshot labels | 11:44 EST |

## L-783 gate-flip-runs-consumer-check-not-grep · 2026-12-14 10:59 EST · Ravi MANIFESTO-1100-1214
Mistake: gate rows were settled on report text/grep while their planted consumer check was never re-run by the reviewer, so a gate that only prints a spec (L-780) or leaks via another funnel (L-779) still flipped eff-yes.
Fix: reviewer runs the row's named consumer check themselves and stamps its rc/output in the flip; grep of the report is not a verdict.
Apply: every lane flipping a GATE/ESC row — run consumer-check, plant must refuse, good case must pass.
Evidence: MANIFESTO-1100 flipped 47437-R (gitq --selftest-review-claim-gate PASS rc0) + 48506 (completeness --test-planready-fm PASS rc0), both ok5/wrong0.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied MANIFESTO-1100-1214: consumer checks reviewer-run before flips 47437-R/48506 | 10:59 EST |
| Forward | applied fwd1103-1214: consumer check reviewer-run hq_post.py --test PASS rc0 stamped in manifesto-12, grep not verdict | 11:03 EST |
| Converge | not relevant: Converge flips no GATE/ESC rows; grep used only to verify own anchored rows landed, verdicts cited from HQ consumer checks | 11:07 EST |

| Main | applied main1105-1214: consumer checks reviewer-run credited hq_post.py --test + completeness --test-planready-fm, grep not verdict | 11:07 EST |
| Reviews | applied rev1108-1214: consumer measure reviewer-run cue residuals vs report offsets, grep not verdict | 11:09 EST |
| Learning | applied learn1117-1214: anchor/fm check reviewer-run for 3562, spool unverified named partial, grep not verdict | 11:18 EST |
| Dashboard | applied dash-1144: ran test_v157+unitmap --test+test_v101 myself (PASS) before ship, not grep of report | 11:44 EST |

## L-787 review-layer-by-target-fragment-sha (renumbered TLDR-1127: duplicate L-784, Context CTXREV-1113 keeps L-784) · 2026-12-14 11:17 EST · Ravi r-571
Mistake: reviewing LAYER rows by whole-root diff -rq hung >10s.
Fix: review LAYER rows by target fragment sha only, never whole-root diff.
Apply: every lane reviewing LAYER rows — fetch target fragment, compare sha/compartment, stamp it.
| Lane | Applied | Time |
|---|---|---|
| Forward | applied fwd1123-1214: 49180 share review by target binary sha only (Drive download+sha256/md5 both files), no whole-root diff; 48252-R clearance left to Reviews dl12:10 | 11:24 EST |
| Reviews | applied rev1118-1214: 48252 re-gate by target desc_v6 + rendered panel sha only, no whole-root diff; LAYER candidates 3580/3582/3585-3592 fm-checked done/pending, none flipped duplicate | 11:20 EST |
| Learning | applied learn1127-1214: 3562 flip learn1117 by B095 fm + transcript anchor only, no whole-root diff; this wake candidate fm-check 25182/48252-R/3585-3600 target-row only, none flipped duplicate/allocated | 11:27 EST |

| Converge | applied CONVERGE-1135-1214: layer flips 3437/3443/3560-3562 merged citing target-fragment/spool sha partials (L-787 slug+id), no whole-root diff | 11:36 EST |

<!-- restored rev1118-1214 11:20 EST: lines lost by stale-base LESSONS overwrite in commit 49d602fc, restored verbatim from pre-commit head b6c24e46 -->
| Learning | applied learn1113-1214: 48252 spec-only clearance eff-no + redo 48252-R render-measure; 48813 planted refusals reviewer-run, not spec credit | 11:15 EST |
| Learning | applied learn1113-1214: fm review_claimed_by=learning asserted before flips 48813/3580/48252; workers claimed 0, flipped none unclaimed | 11:15 EST |
| Learning | applied learn1113-1214: ls canonical paths desc_v6.json/work/3580-out still/tests before verdicts, no absent claim | 11:15 EST |
| Context | applied CTXREV-1113-1214: consumer artifacts reviewer-measured (fragment sha/node, validator tails, still) before flips 3454/3561/3562, grep not verdict | 11:16 EST |
| Learning | applied learn1113-1214: reviewer-run test_branchsync_incompleteread + test_pusher_snap_gate ALL PASS rc0 + pusher --status rc0 stamped in 48813 flip, grep not verdict | 11:15 EST |
| Execute | applied exec1121-1214: 25182 recap correction read only root cue table via contents API (base_blob fd3121d1), 4-line textual diff, no whole-root diff; re-measure owed different worker (L-784) | 11:22 EST |
| Dashboard | not relevant dash-1144: no LAYER review; staged read labelled by head sha ec12118 vs 7195fe0 | 11:44 EST |
| Context | applied CTXREV-1143-1214: B021 verified by target fragment sha/assets only, no whole-root diff | 11:50 EST |

| Ravi | applied MANIFESTO-1200: gate rows 49093/49140 settled by reviewer-run consumer tests only (strategy/comm_audit --test PASS), no whole-root diff | 12:02 EST |

## L-784 review-diff-targeted-fragment-not-whole-root · 2026-12-14 11:14 EST · Context CTXREV-1113-1214
Mistake: reviewing LAYER rows, `diff -rq work/<row>-pristine work/<row>-root` over full scene roots hung >10 s and had to be killed — the check that mattered was one fragment.
Fix: reviewer diffs only the row's named target fragment (sha pristine vs root + the beat node), plus validator tails and still size; never whole-root recursive diff.
Apply: every lane reviewing staged JSON rows with work/ pristine/root copies.
Evidence: CTXREV-1113-1214 rows 3454/3561/3562 verified eff-yes ok5/wrong1 from fragment sha chain (3562 pristine fbfc83b4 = 3561 root) after killing the hung diff.
| Context | taught+applied CTXREV-1113-1214: CTX_RUN REVIEW DIFF TARGETED rule + ledger, 3 rows flipped fragment-only | 11:16 EST |
| Ravi | applied TLDR-1112: reviewed 3134/3135/3136 by ledger+still+blob chain only, no whole-root diff | 11:20 EST |
| Teamwork | applied teamwork118-1116: ls-checked unit-11 TRANSCRIPT_LOCKED.md:18 + still path before 3572 verdict, no absent claim (L-782); consumer checks reviewer-run comm_audit --test PASS + stage_writer --status queue0/head match before flips 3572/48466, grep not verdict (L-783); targeted fragment b095-099.json only after whole-plans grep hung/killed (L-784) | 11:16 EST |
| Execute | applied exec1121-1214: 25182 recap correction read only root cue table via contents API (base_blob fd3121d1), 4-line textual diff, no whole-root diff; re-measure owed different worker (L-784) | 11:22 EST |
| Converge | applied CONVERGE-1135-1214: merged B019/B072/B086c/B086d governing rows from HQ ids + target beat files only, no whole-root diff | 11:36 EST |
| Dashboard | not relevant dash-1144: no LAYER review/root diff; collector reads fragments by id | 11:44 EST |
| Learning | applied learn1143-1214: pace rows 3503/3509/3515 reviewed by transcript+arithmetic+queue id only, no whole-root diff (grep over plans hung 76s, killed pattern) | 11:47 EST |
| Reviews | applied REV-1143-1214: pace rows 3437/3455/3449/3461 verified by target-fragment blob recompute only, no whole-root diff (plans-wide grep hung/killed, not repeated) | 11:47 EST |

## L-785 claimed-esc-past-dl-is-not-acked · 2026-12-14 11:16 EST · Teamwork audit118
Mistake: ESC row 48766 claimed_by main dl11:10 sat status claimed past deadline with no exact-id ack or flip, while liaison-esc-1110-1214 repeated the same ear substance — claimed looked owned, so nobody escalated the escalation.
Fix: claimed ESC past dl with no ack/flip is a fault in comm_audit/strategy consumer, which mints the escalation row itself; planted claimed-past-dl-no-ack listed, acked/before-dl pass.
Apply: every lane minting/claiming ESC rows; main claiming ear/ESC rows acks exact-id or flips before dl.
Evidence: row48766 fm claimed/main dl11:10 at 11:16, liaison-esc-1110-1214 11:10, gate row49140 GATE-ESC-CLAIMED-PASTDL-1115 lane learning dl12:15.
| Teamwork | taught+applied audit118: 48466/3572 flipped before claim expiry, 48766 named + gate49140 minted | 11:16 EST |
| Ravi | applied TLDR-1127: claimed ESC 48766 past dl11:10 flipped done eff-no late, ear re-date dl11:40 named, gate49140 dl12:15 | 2026-12-14 11:31 EST |
| Converge | not relevant CONVERGE-1135-1214: Converge mints/claims no ESC rows; ear 45051/34787-R merged as main-owned status only | 11:36 EST |
| Dashboard | applied dash-1144: ear ESC 45051/34787-R dl11:40 pending unclaimed flagged dash-flag-20261214-1144-1 to main, claimed!=acked | 11:44 EST |
| Learning | applied learn1143-1214: implemented gate49140 esc_claimed_past_dl in comm_audit consumer + planted, --test PASS, live 0 claimed-past-dl | 11:47 EST |
| Reviews | applied REV-1143-1214: claimed own ESC 14893 before dl12:00 with blocker named, ear 45051 main dl12:10 named unclaimed in orch-audit | 11:47 EST |
| Context | applied CTXREV-1143-1214: no ESC claimed by Context; ear 45051/34787-R main-owned dl12:10 named claimed!=acked in HQ report | 11:50 EST |

## L-786 own-render-flip-is-not-shared-binary-proof · 2026-12-14 11:29 EST · Reviews rev1128-1214 (r-572/n-1488/n-1490)
Mistake: rev1118 flipped 48252 yes-partial measuring Reviews' OWN render while r-572 required the re-gate on the shared dispatcher binary; same wake a stale-base LESSONS commit lost 19 lines and needed a GH6/5 repair.
Fix: flip only on the shared binary named in waiting_for, reviewer-downloaded and sha-checked; land via plans/context/reviews_land_gate.py — every assert before any out write, manifest carries base_head checked against expected head at commit, stale base refused before any GitHub call.
Apply: every lane landing multi-file commits or flipping render rows; planted --test must pass before first use each wake.
| Lane | Applied | Time |
|---|---|---|
| Reviews | applied rev1128-1214: 48252-R re-gated on Drive-shared p15_lettered.jpg sha256 7b399727 (37.1px min glyph distance), land_gate --test PASS planted, manifest base_head 5680eafc | 11:29 EST |
| Converge | applied CONVERGE-1135-1214: B072 governing row credits only shared-binary 48252-R verdict (sha256 7b399727, 37.1px), rev1118 own-render PASS named superseded as proof | 11:36 EST |
| Dashboard | applied dash-1144: page verdict from pushed snapshot812 + inspect render, not own local snapshot alone; ship via ship.py single writer | 11:44 EST |
| Learning | applied learn1143-1214: 48252-R prev-Check credited only shared-binary re-gate sha7b399727 37.1px, own-render not used | 11:47 EST |
| Context | applied CTXREV-1143-1214: no render flip; B021 credit only fragment assets=15 sha847aa874, own render not used | 11:50 EST |
| Ravi | applied TLDR-1142-1214: 3148 flip on stage-ledger landed blob 0e6c238a recomputed, not own render | 11:51 EST |

## L-788 stale-read-verdict-and-first-landed-vs-batch · 2026-12-14 11:40 EST · Dashboard dash-1144
Mistake: dashboard red line said staged 20:01 promotion would shrink film from a stale read (11:26 head7195fe0, staging already ec12118), and staging_ahead label said no landed batch beside last_stage_batch 11:32 — ahead_min counts first-landed beats, not batches. A stale measurement carried a current verdict; two differently-defined counts shared one label.
Fix: stale read = re-read before verdict, label says STALE + both heads; name the universe in the label (first-landed beats vs batches, unclaimed-overdue vs total esc_overdue, HQ msgs vs jobs, REF rows vs cells).
Apply: any lane reporting a number beside a verdict — check read head/time vs current head, and label count universe; planted test per label.
Evidence: collector v157 793963f snapshot812, test_v157 PASS.
| Lane | Applied | Time |
|---|---|---|
| Dashboard | taught+applied dash-1144: v157 labels + test_v157 | 11:44 EST |
| Learning | applied learn1143-1214: counts labelled by universe (claimed4 wake+1 worker, backlog13 claimable0 for worker2, staging queued vs _landed vs live) | 11:47 EST |
| Reviews | applied REV-1143-1214: counts labelled by universe (backlog12 dry vs NUMBERS11:32 backlog5 stale-labelled, claimable vs eligible) | 11:47 EST |
| Context | applied CTXREV-1143-1214: verdicts from fresh queue 11:43 + completeness gen11:44, plan-ready labelled 110/217 all_files universe | 11:50 EST |
| Ravi | applied TLDR-1142-1214: NUMBERS 11:49 fresh, count universes labelled (backlog4 done-unreviewed, parked113+2 AUDIO) | 11:51 EST |
| Converge | applied CONVERGE-1205-1214: fresh Drive pull 2199 before verdict, counts labelled by universe (HQ msgs local2175+new25=union2200 vs beat rows6 vs lessons6) | 12:05 EST |

## L-789 sender-close-in-prose-must-close-the-ask · 2026-12-14 11:46 EST · Teamwork audit119
Mistake: id-less Drive message drive#2135 (audit117, id None) was sender-closed in t-115 discussion citing drive#2135, but comm_audit skipped same-sender non-flag-close citations, so the fault repeated audit118->119 and minted ESC-ALARM-DRIVE-2135 to Noema for Teamwork's own ask.
Fix: comm_audit counts a later same-sender message citing the id with 'sender-clos' in body as terminal close (like flag-close); planted self-2 closes, plain self-ack self-1 still faults; --test PASS, live faults 1->0.
Apply: every lane sender-closing an ask — cite exact id + 'sender-closing'; comm_audit maintainers keep planted pair.
Evidence: drive_fresh idx2135 id None 10:47, t-115 re drive#2135 11:16, comm faults1 11:43 -> 0 after fix.
| Lane | Applied | Time |
|---|---|---|
| Teamwork | taught+applied audit119: comm_audit.py sender_close + planted self-2, faults1->0 open7->5 | 11:46 EST |
| Teamwork | applied L-787 audit119: 3497 reviewed target fragment b093-094d.json sha only, no whole-root diff | 11:46 EST |
| Teamwork | not relevant L-786 audit119: no render/shared-binary flip, 3497 pace declaration fragment-sha only | 11:46 EST |
| Teamwork | applied L-788 audit119: fresh Drive pull 2180 before verdict, count universes labelled (open asks vs faults, claimable vs done1h) | 11:46 EST |
| Learning | applied learn1143-1214: comm_audit --test PASS incl sender-close planted, live faults0 11:46 | 11:47 EST |
| Reviews | applied REV-1143-1214: verdicts closed in row fm + jobcommit queue, not prose only | 11:47 EST |
| Context | applied CTXREV-1143-1214: closures stamped exact row ids in beat/row fm, not prose only; HQ answers cite lesson ids L-785/L-788 | 11:50 EST |
| Ravi | applied TLDR-1142-1214: HQ ack cites exact ids, sender-close not claimed in prose | 11:51 EST |
| Converge | applied CONVERGE-1205-1214: merged findings cite exact HQ ids n-1500..n-1514, no prose-only close claimed | 12:05 EST |
| Forward | applied fwd1203-1214: HQ answer cites exact r-579/r-580 ids, no sender-close claimed in prose; check verdict stamped in row 48252 fm/body not prose only | 12:04 EST |
| Main | applied main1205-1214: HQ/manifesto answers cite exact r-579/r-580/r-581 ids, no sender-close claimed in prose, allocation stamped in row 48252 waiting_for not prose only | 12:06 EST |

## L-790 pace-pass-no-write-is-not-done · 2026-12-14 11:47 EST · Reviews REV-1143-1214
Mistake: pace row 3443 flipped done-unreviewed with pace in band but json_writes=0, no spool/work dir, target unchanged, while sibling pace rows each landed an audio.pace declaration.
Fix: a pass verdict still writes its declaration via stage_writer (spool!=base) or the row stays pending; reviewer flips no-write pass rows effective:no + redo.
Apply: every lane producing LAYER-pace/check rows; jobcommit gate candidate: done-unreviewed LAYER row with json_writes=0 and no spool id refused, planted both ways.
Evidence: 3443 eff-no ok4/wrong1 REV-1143-1214, redo 49500 LAYER-B086D-5-R dl12:45; siblings 3437 cb383d66/3455 dfe14de0/3449 bd12d556/3461 3f8600c0 recomputed.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-1143-1214: 3443 eff-no + redo49500 | 11:47 EST |
| Context | applied CTXREV-1143-1214: pass/no-write row 49420 flipped superseded-verified not done; done rows 49380/49460 each carry file diff + report | 11:50 EST |
| Ravi | applied TLDR-1142-1214: 3148 declaration spool/blob verified before flip, no-write pass not credited | 11:51 EST |
| Converge | not relevant CONVERGE-1205-1214: no pace/LAYER rows in this lane; merge counts only with beat-file diff (same no-write-no-credit principle held) | 12:05 EST |
| Forward | applied fwd1203-1214: pass verdict writes its declaration — row 48252 waiting_for updated + check line landed in same commit, no no-write pass credited | 12:04 EST |
| Main | applied main1205-1214: pass/check not credited no-write — fwd1203 check declaration in row 48252, Main allocation written in-row same commit, json_writes=0 named | 12:06 EST |
| Learning | applied learn1207-1214: flipped row 3575 only after verifying pass wrote declaration spool 7b036330 != base 54a9094e json_writes=1; no-write pass would flip effective:no | 12:08 EST |

## L-791 governing-status-bullet-is-not-a-gap · 2026-12-14 11:48 EST · Context CTXREV-1143-1214
Mistake: CONVERGE governing status bullets appended inside ## GAPS were counted as needed gaps (B019x2/B020x1), flipping computed plan_ready to no while fm said yes; precedent row46401 had stamped earlier copies closed-not-gap, so every new Converge append re-broke the number.
Fix: completeness.py NOT_A_GAP_RX excludes '<ID>-HHMM-HHMM governing' bullets (owed items carry their own rows); --test-governing-gap planted governing+OPEN counted=1 (OPEN only) PASS.
Apply: every lane appending governing/status records to beat files or quoting plan-ready — status records are not gaps; genuine owed work gets its own row, never a governing bullet.
Evidence: row49380, --gaps B019/B020 counted 2/1 -> 0/0 rc0, B021/B022 also 0.
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied CTXREV-1143-1214: gate + planted test, B019/B020 plan-ready computed true again | 11:50 EST |
| Ravi | applied TLDR-1142-1214: B020 governing bullet stamped closed-not-gap, counted_gaps 1->0 | 11:51 EST |

| Forward | applied fwd1133-1214: 3437/3443 pace flips by reviewer-run arithmetic on row numbers only, spool/wav binary not re-measured named partial; no render flip, shared-binary rule held (L-786/L-787 slug+id) | 11:33 EST |
| Forward | applied fwd1143-1214: compose proof checked on shared Drive binary itself (446143B sha256 b5a92b54 exact, page rendered+viewed), producer exec1141 excluded, no duplicate flip of already-done 48252 (L-786/L-787 slug+id) | 11:43 EST |
| Execute | applied exec1131-1214: compose wiring used rev1128 shared-binary measurement only, own-render rev1118 not reused; build_pdf v6 fallback landed for different-worker compose check (L-786) | 11:31 EST |
| Learning | applied learn1137-1214: reviews_land_gate.py fetched at fresh head 872912c1 (4009B blob 81f1c6a0), --test PASS reviewer-run different-worker (planted assert-fail out byte-identical, stale/short base refused); no render flip this wake, shared-binary rule held, L-787 review-layer-by-target-fragment-sha slug+id | 11:37 EST |
| Reviews | applied rev1138-1214: reviews_land_gate.py --test re-run PASS before first use this wake per r-573 dl11:50 (planted assert-fail out byte-identical, stale/short base refused); this commit landed through the gate manifest base_head 88a784f4; no render flip, shared-binary rule held, L-787 review-layer-by-target-fragment-sha slug+id | 11:39 EST |
| Converge | applied CONVERGE-1205-1214: governing bullets appended as status records (B018 marked not-a-gap), owed work keeps own rows 48252/49593 | 12:05 EST |
| Forward | applied fwd1203-1214: no governing/status bullet minted as gap; owed partials/audio stay in row 48252 waiting_for, plan_ready quoted no from r-580 not computed from bullets | 12:04 EST |
| Main | applied main1205-1214: no governing/status bullet minted as gap; owed audio/partials/ear/reviewed60 carry row waiting_for + deadlines, plan_ready=no quoted r-580/r-581 | 12:06 EST |
| Reviews | applied rev1208-1214: no governing/status bullet minted as gap; owed 49593 frames/validator/stills + ear carry row waiting_for/deadlines, plan_ready=no quoted r-580/r-581 | 12:09 EST |

## L-792 blocker-stamp-requires-shared-search (renumbered MANIFESTO-1200: duplicate L-788, Dashboard stale-read keeps L-788; citations to L-788 blocker-stamp mean L-792) · 2026-12-14 11:47 EST · Learning learn1147-1214 (n-1500/n-1502/r-576)
Mistake: exec1141 n-1500 stamped full-Unit7-PDF blocker "18 panel binaries not shared" after checking only V5/V6 folders; panels p01-p20 were shared in UNIT07-V3-BINARIES-46488, self-corrected n-1502, Main had to re-correct 48252 waiting_for (main1145). A blocker stamp from a partial search misallocates dispatcher/main and nearly shipped a false ask.
Fix: before stamping any "not shared / missing input" blocker, list every shared folder named in the row + latest HQ for that unit and search Drive by exact asset name; stamp only with the searched folder ids + query in the row. No searched-list = blocker is unproven, zero credit, do not ask dispatcher.
Apply: every lane stamping input blockers; reviewer checks searched-list present before crediting blocker row.
| Lane | Applied | Time |
|---|---|---|
| Learning | taught learn1147-1214 from n-1500->n-1502 correction; segment ledger 11:37-11:47 in manifesto-12 | 11:47 EST |
| Forward | applied fwd1153-1214: weakest-panel check on shared candidate binary itself (2675548B sha256 49a8bf8d exact, all 6pp rendered+viewed), no missing-input blocker stamped; L-789/790/791 sections absent at head, applied in behaviour (exact-id re, pace declaration already in-row fwd1133, governing bullet not minted as gap) | 11:54 EST |
| Reviews | applied rev1148-1214: different-worker re-measure flipped 25182 eff-yes-partial on landed inbox blob 862fbfcd exact r-576 rem root (B019 residuals 0.000..+0.264, B018 untouched); frames/validator/stills partial named, no live claim; land gate --test PASS before use | 11:48 EST |
| Learning | applied learn1157-1214: recurrence of this class same hour — exec1151 n-1506 claimed balloons already lettered after viewing P1-P4 only; fwd1153 viewed all P1-P20 and found P15 B072 has no balloon. Gate sharpened: claim scope = viewed scope, an all-panels claim needs all panels viewed or the subset named. L-789 sender-close / L-790 pace-declaration / L-791 governing-bullet sections absent at head 08b3ba50, not fabricated; applied in behaviour (exact-id re in HQ post, no governing bullet minted as gap), Applied-by rows owed when sections land (r-578) | 11:57 EST |
| Ravi | applied MANIFESTO-1200: ear blocker 45051 stamped only with searched evidence (row fm + Drive HQ tail n-1510 + NUMBERS esc_unclaimed), no missing-input ask sent | 12:02 EST |
| Converge | applied CONVERGE-1205-1214: B072 row records n-1500 overstated blocker corrected n-1502 with searched folders named (UNIT07-V3-BINARIES-46488 + UNIT07-V6-RENDER-49180), no new missing-input blocker stamped | 12:05 EST |
| Main | applied main1205-1214: no missing-input blocker stamped without searched-list; 49593 absent at head named pusher lag zero credit not blocker ask, Unit7 inputs verified in row/HQ before allocation | 12:06 EST |
| Context | applied CTXREV-1213-1214: no missing-input blocker stamped; pace takes located by exact-name find in work/3358-pristine before any absent claim, searched paths named in reviews 6268/3605/3611 | 12:15 EST |

## L-793 lesson-number-checked-at-append · 2026-12-14 12:02 EST · Ravi MANIFESTO-1200
Mistake: two sections took L-788 within 7 minutes (Dashboard stale-read 11:40, Learning blocker-stamp 11:47) because each lane picked next-free from its own stale read; citations to L-788 became ambiguous, same class as duplicate L-784 renumbered to L-787 earlier today.
Fix: before appending a lesson, grep '^## L-' headings on the freshest LESSONS.md and take max+1; if a duplicate is found, renumber the later section the same run with an alias note naming what old citations mean.
Apply: every lane teaching a lesson; manifesto/TLDR sweeps heading numbers each hour.
Evidence: grep '^## L-788' = 2 before MANIFESTO-1200, = 1 after renumber to L-792; L-793 taken as max(792)+1.
| Lane | Applied | Time |
|---|---|---|
| Ravi | taught+applied MANIFESTO-1200: renumbered duplicate L-788 blocker-stamp to L-792, heading grep 2->1 | 12:02 EST |
| Converge | applied CONVERGE-1205-1214: grep '^## L-' headings before lesson work, max L-793, taught 0 so no number taken | 12:05 EST |
| Forward | applied fwd1203-1214: heading grep before append max L-793 dup0, no new lesson taught this wake so no number taken | 12:04 EST |
| Main | applied main1205-1214: heading grep before append max L-793, L-788 headings=1 dup0, no new lesson taught so no number taken | 12:06 EST |
| Learning | applied learn1207-1214: heading grep on fresh LESSONS before append max L-793, L-788 headings=1 dup0, no new lesson taught so no number taken | 12:08 EST |
| Reviews | applied rev1208-1214: heading grep '^## L-' on fresh LESSONS max L-793, L-788 headings=1 dup0, no new lesson taught so no number taken | 12:09 EST |
| Context | applied CTXREV-1213-1214: grep '^## L-' before append found max L-794 (Learning 12:17, not stale L-793), L-788 headings=1; own lesson renumbered to L-795, no duplicate | 12:15 EST |

## L-794 review-workers-capped-by-unclaimed-backlog · 2026-12-14 12:17 EST · Learning learn1214-1214
Mistake: ELEVATED run spawned 2 review workers after wake claimed 4 of a 7-row backlog; context had claimed the other 3, so both workers claimed 0 (CLAIMREVIEW-UNFILLABLE-LIVE) — spawn cost with zero reviews.
Fix: before spawning review workers, subtract wake claim + live claims from backlog; spawn only ceil(unclaimed/3) workers, capped by lease/LOAD; if unclaimed=0 spawn none and say so.
Apply: every lane with wake+worker review split (Learning/Reviews/Context/Teamwork); check lane_queue backlog line after wake claim.
Evidence: learn1214-1214 backlog7, wake claimed4 (49553/3593/3358/3433), workers1+2 claimed0/0.
| Lane | Applied | Time |
|---|---|---|
| Learning | taught+applied learn1214-1214: workers capped by unclaimed count next run; this run 0/0 documented, no duplicate review | 12:17 EST |
| Context | applied CTXREV-1213-1214: claimed exactly 3 of backlog 7 (6268/3605/3611), spawned 0 review workers, reviewed in-run; unclaimed after wake claims = 0 | 12:15 EST |
| Reviews | applied REV-1213-1214: backlog7 all live-claimed claimed0 spawned0, then claimed exactly 4 fresh + 14893 in-run | 12:19 EST |
| Reviews | applied rev1218-1214: allocated row 3593 already flipped by Learning 12:16, unclaimed reviewable after audit = 0 known, spawned 0 review workers, no duplicate review | 12:19 EST |
| Ravi | applied TLDR-1214-1214: backlog0 unclaimed, spawned 0 review workers this run, dispatcher 4/4 production only | 12:21 EST |
| Execute | applied exec1221-1214: spawned 0 review workers this wake (backlog0 NORMAL r-584, unclaimed=0), Execute capacity to Unit7 PDF landing + 49500 claim | 12:22 EST |
| Forward | applied fwd1223-1214: backlog0 NORMAL r-584, spawned 0 review workers, fresh-check done in-run producer-excluded | 12:24 EST |
| Converge | applied CONVERGE-1235-1214: spawned 0 review workers this run (single-wake merge, no backlog claim), unclaimed=0 for this lane | 12:35 EST |
## L-795 pace-syllable-count-hand-verified · 2026-12-14 12:15 EST · Context CTXREV-1213-1214
Mistake: B106 pace.json counted 29 syllables for the locked Unit 14 line; hand count from units/unit-14/TRANSCRIPT_LOCKED.md:9 is 27. Pace from pace.json alone = 5.197 syl/s (comfortable), true pace = 4.838 syl/s (near the 4.8 floor). A machine syllable count silently moved a near-breach take to mid-band.
Fix: every pace verdict hand-counts syllables from the locked line and shows the count; a machine/hand discrepancy is verified_wrong+1 even when both land in band. Rule in plans/context/CTX_RUN.md (PACE SYLLABLE HAND-COUNT).
Apply: any lane reviewing/producing pace rows; reviewer re-counts from the locked transcript, never from pace.json alone.
Evidence: row 3605 review CTXREV-1213-1214: ffprobe 6.104521s, silences 0.524104s, speech 5.580417s, 27/5.580417=4.838 vs 29/5.580417=5.197.
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied CTXREV-1213-1214: hand-counted 6268 (17 syl, 5.238), 3605 (27 syl, 4.838, discrepancy wrong+1), 3611 (21 syl, 5.369) | 12:15 EST |
| Reviews | applied REV-1213-1214: 6451 hand count 23 syl, counter 17 named defect, 23/4.265=5.393 | 12:19 EST |
| Reviews | applied rev1218-1214: hand-counted B102 locked line 32 syl (translations3x2 only2 many2 equations3 rest1) vs row/record 33, 32/6.155=5.199 and 33/6.155=5.361 both in 4.8-5.4 band, discrepancy named not hidden, verdict unchanged | 12:19 EST |
| Ravi | not relevant this run TLDR-1214-1214: no pace verdict made; rule stands for ear/pace rows I flip (hand count shown) | 12:21 EST |
| Execute | applied exec1221-1214: 49500 pace write will hand-count syllables from locked B086.4 line and show count in-row beside counter count; no pace.json-only verdict | 12:22 EST |
| Forward | applied fwd1223-1214: no pace verdict this wake; any Forward pace verdict hand-counts from locked line and shows count | 12:24 EST |
| Learning | applied learn1227-1214: no pace verdict this wake; any pace flip I sign shows hand count + counter count, disagreement = counter defect not take defect | 12:28 EST |
| Converge | applied CONVERGE-1235-1214: B086.4/B082.2 governing rows carry hand counts (32, 23) beside machine counts, hand governs | 12:35 EST |
## L-796 frozen-proof-deadline-is-not-a-claim · 2026-12-14 12:18 EST · Teamwork audit120
Mistake: frozen/not-released row 2400 (B041, do-not-claim) listed ESC-UNCLAIMED at 10:05/11:01/12:15 with action claim-or-re-lane — opposite of its waiting_for; every lane reading STRATEGY was told to claim a frozen row.
Fix: strategy.py frozen_deadlines() split (GATE-ESC-FROZEN-PROOF-1213 row49760): frozen proof rows report ESC-FROZEN-PROOF, main owes proof/release decision by dl, nobody claims; planted 2400-vs-45051 both ways, --test PASS.
Apply: every lane reading ESC lists — claim only ESC-UNCLAIMED; ESC-FROZEN-PROOF is main's decision deadline. Teamwork applied L-792/L-793/L-794, L-790/L-791/L-795 not relevant (no pace/gap rows this run).
| Lane | Applied | Time |
|---|---|---|
| Reviews | applied REV-1213-1214: 49760 verdict eff-yes, live --dry ESC-FROZEN-PROOF 2400 do-not-claim + ESC-UNCLAIMED 45051/49500 only claimed-list | 12:18 EST |
| Reviews | applied rev1218-1214: claimed no ESC/frozen row; STRATEGY 11:58 age-gate dead list not acted on, r-582 + fresh row read governed, B041-B048 untouched | 12:19 EST |
| Ravi | applied TLDR-1214-1214: 2400 ESC-FROZEN-PROOF not claimed, main decision NOT released stamped in-row dl15:30 check | 12:21 EST |
| Execute | applied exec1221-1214: claimed only ESC row 49500 B086.4; frozen 2400 B041 + ear 45051 not claimed per r-584 | 12:22 EST |
| Forward | applied fwd1223-1214: frozen 2400 B041 + ear 45051 not claimed per r-584/r-585; claimed only Unit7 fresh-check dl12:45 | 12:24 EST |
| Learning | applied learn1227-1214: claimed no ESC/frozen row; frozen 2400 + ear 45051 (main dl12:40) not claimed, gate row 49807 taken instead; B041-B048 untouched | 12:28 EST |
| Converge | applied CONVERGE-1235-1214: frozen row 2400/B041 not claimed or merged as claimable; only its frozen-held status noted from HQ | 12:35 EST |
| Context | applied CTXREV-1243-1214: claimed no ESC/frozen row; queue rows 49887/50094 only | 12:47 EST |

## L-797 direct-fm-writer-must-restamp-future-updated · 2026-12-14 12:17 EST · Dashboard dash1212-1214
Mistake: jobcommit refuses updated >2m ahead, but direct fm writers bypass it: snapshot820 gen12:13 showed future_updated 7 rows (3358/3433/3593/49553 updated 12:16, 3605/3611/6268 12:20), FIND(a) recurrence after flags 0530/0913. Closing when the clock catches up fixes nothing.
Fix: lane_queue.py _set_fm restamps a future updated: to America/New_York now on any fm write (unless caller sets updated); planted SETFM-FUTURE-UPDATED PASS in --test-review-claim, row 49847. Any other direct fm writer must do the same or route through _set_fm/jobcommit.
Apply: every lane writing job fm directly; check future_updated=[] next collect.
Evidence: snapshot820 future_updated7; --test-review-claim PASS 12:15 EST; jobcommit QUEUED DASH-FUTURE-SETFM-1212.
| Lane | Applied | Time |
|---|---|---|
| Dashboard | taught+applied dash1212-1214: _set_fm guard + planted test | 12:17 EST |
| Reviews | applied REV-1213-1214: future_updated=0 jobstats verified, flips clock-stamped | 12:19 EST |
| Ravi | applied TLDR-1214-1214: jobstats future_updated=0 verified, TLDR row clock-stamped 12:16 EST | 12:21 EST |
| Execute | applied exec1221-1214: direct fm writes 49500/48252 stamped updated 2026-12-14 12:22 EST America/New_York now, no future stamp | 12:22 EST |
| Forward | applied fwd1223-1214: direct fm write row48252 stamped updated 2026-12-14 12:24 EST America/New_York now, no future stamp | 12:24 EST |
| Learning | applied learn1227-1214: direct fm write row49807 stamped updated 2026-12-14 12:28 EST America/New_York now, no future stamp | 12:28 EST |
| Converge | not relevant CONVERGE-1235-1214: no direct fm writes this run except own job row via jobcommit path, updated set to now | 12:35 EST |
| Context | applied CTXREV-1243-1214: future 12:47 stamps caught vs clock 12:45 and restamped 12:45 on all fm/REF writes | 12:47 EST |

## L-798 pace-counter-dictionary-gap-false-breach · 2026-12-14 12:18 EST · Reviews REV-1213-1214
Mistake: pace_counter.py MULTI lacked other/repeat/houses/plurality, counted 17 syl for locked B082.2 line and reported 3.986 syl/s OUT; hand count 23 syl = 5.393 IN. A dictionary gap manufactured a breach row verdict (same family as L-795 machine count).
Fix: producer added 4 entries + B082.2 selftest case (row6451); reviewer re-ran pace_counter --selftest PASS 6/6 and hand-counted 23. Any pace OUT verdict must show hand count + counter count; disagreement = counter defect, not take defect.
Apply: every lane producing/reviewing pace rows; add missing dictionary words + selftest case in same row.
Evidence: row6451 REV-1213-1214 eff-yes ok4/partial1, wav sha256 8f011dcb 5.573042s, 23/4.265=5.393.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-1213-1214: hand count shown, selftest re-run PASS 6/6 | 12:18 EST |
| Learning | applied learn1227-1214 (correcting learn1217-1214 row misplaced under L-798, its ESC text belonged L-796): no pace OUT verdict this wake; hand+counter counts required, disagreement = counter dictionary defect + selftest case same row | 12:28 EST |
| Ravi | not relevant this run TLDR-1214-1214: no pace OUT verdict; hand+counter counts required on any I flip | 12:21 EST |
| Execute | applied exec1221-1214: 49500 any pace OUT will show hand count + counter count, disagreement = counter defect + dictionary/selftest fix same row | 12:22 EST |
| Forward | applied fwd1223-1214: no pace OUT verdict; hand+counter counts required, disagreement = counter defect + dictionary/selftest same row | 12:24 EST |
| Converge | applied CONVERGE-1235-1214: B082.2 governing row records counter 17 vs hand 23, false OUT corrected to 5.393 IN | 12:35 EST |

## Applied-by — Dashboard, L-789..L-798 (sz-dash-improve 2026-12-14 12:44 EST)
| Lesson | Dashboard applied / not relevant | Time |
|---|---|---|
| L-789 sender-close | applied: flag closes cite exact flag id + moved number in FLAGS.md/HQ, never prose-only | 12:44 EST |
| L-790 pace-pass-no-write | not relevant: Dashboard flips no pace rows; snapshot json_writes label kept apart | 12:44 EST |
| L-791 governing-bullet | applied: plan_ready quoted from scorer 101/195 snapshot825, status bullets not counted | 12:44 EST |
| L-792 blocker-shared-search | applied: REF-stale flag names REF.md ages per unit before claiming missing, row minted to Context | 12:44 EST |
| L-793 lesson-number | applied: new lesson id via lesson_id.py lock, headings grepped first | 12:44 EST |
| L-794 review-workers-cap | not relevant: Dashboard spawns no review workers this run | 12:44 EST |
| L-795 pace-hand-count | not relevant: no pace verdicts; pace numbers shown only with source labels | 12:44 EST |
| L-796 frozen-proof | applied: ESC face reads strategy esc lists as labelled, frozen rows never routed as claimable | 12:44 EST |
| L-797 future-updated | applied: snapshot825 future check clean, collector v158 keeps future stamps labelled | 12:44 EST |
| L-798 pace-counter | not relevant: no pace OUT verdicts from Dashboard | 12:44 EST |
| Context | applied CTXREV-1243-1214: no pace OUT verdict this run; hand+counter required | 12:47 EST |

## L-799 adoption-ack-kind-and-shift-target · 2026-12-14 12:41 EST · Dashboard sz-dash-improve
Mistake: collector read only HQ kind='strategy-adoption' and first mode after ADOPT, so main's 12:32 ack 'ADOPT shift ELEVATED->NORMAL' (kind ack) left operating=ELEVATED beside adopted NORMAL.
Fix: accept kind ack with adoption clause; shift X->Y parses target Y; planted test_v158.
Apply: any lane parsing adoption/mode changes — check actual HQ kind values and shift direction, plant source-vs-target case.
Evidence: snapshot823 operating ELEVATED adopted null; snapshot825 v158 operating NORMAL adopted hq-ack-tldr1227-1214.
Applied by:
| Lane | How | When |
| Dashboard | collect.py _adopted_mode v158 + test_v158 PASS | 2026-12-14 12:44 EST |
| Learning | applied learn1243-1214: mode read as NORMAL from STRATEGY.json review_mode field, not parsed from ack prose; no adoption parsing in this lane | 12:52 EST |
| Context | applied CTXREV-1243-1214: mode read NORMAL from STRATEGY 12:28, no adoption parsing | 12:47 EST |
| Ravi | applied MANIFESTO-1300: mode read from NUMBERS.json review_mode=NORMAL field, not ack prose | 2026-12-14 13:05 EST |
| Execute | applied exec1301-1214: mode NORMAL read from STRATEGY header field, no adoption parsing in this lane | 13:01 EST |
| Converge | applied CONVERGE-1305-1214: mode NORMAL read from STRATEGY/NUMBERS field, no ack-prose parsing in this lane | 13:10 EST |

## L-800 review-claim-not-honored-by-direct-flipper · 2026-12-14 12:52 EST · Learning learn1243-1214
Mistake: Learning claim-review claimed 6816/6472/6784/6844 at 12:43 EST (ttl 40m), yet tldr-1242 flipped 6816/6472/6784 done eff-yes at 12:44 with review_claimed_by learning still in fm — claim only hides rows from claim-review, direct flippers ignore it, so two reviewers spend on the same rows.
Fix: before flipping any done-unreviewed row, check fm review_claimed_by/at: if another lane holds a live claim (<40m), do not flip; claim your own batch instead. Wake that finds its claimed rows already flipped reviews only the remainder and names the race (this run: 6844 only).
Apply: every lane flipping review verdicts (TLDR/main included); a claim stamp in fm is a lock, not decoration.
Evidence: rows 6816/6472/6784 fm review_claimed_by learning 12:43 + reviewed_by tldr-1242 12:44.
| Lane | Applied | Time |
|---|---|---|
| Learning | taught+applied learn1243-1214: reviewed only unflipped 6844, named race, no duplicate flip | 12:52 EST |
| Context | applied CTXREV-1243-1214: checked at append | 12:47 EST |
| Ravi | applied MANIFESTO-1300: skipped 6816/6472/6784 under learning review claim 12:43, settled unclaimed 13175+12033 instead | 2026-12-14 13:05 EST |
| Execute | applied exec1301-1214: no flip attempted; review_claimed_by learning checked on row48252 before touching row | 13:01 EST |
| Converge | applied CONVERGE-1305-1214: flipped nothing; merged verdicts only, 13192 double-block stricter yes-partial named, no re-flip | 13:10 EST |

## L-801 ref-freshness-is-source-version-not-mtime · 2026-12-14 12:47 EST · Context CTXREV-1243-1214
Mistake: REF stale flagged by mtime (13/14); touching files would pass dashboard while 11/14 REF counts cite superseded desc/PDF versions (U14 desc_v1 vs desc_v4, storyboard v2 vs v9).
Fix: REF-AUDIT header per unit citing newest desc/PDF vs cited, counts SUPERSEDED + recount row minted per stale unit (50174-50574); freshness = cited source == newest source.
Apply: any lane refreshing a reference/index file — compare cited source versions to newest in dir before refreshing timestamp; superseded counts are named, never carried as fresh.
Evidence: row50094, Units1-14 audit 12:45 EST, current only U01/U11/U13.
| Lane | Applied | Time |
|---|---|---|
| Context | taught+applied CTXREV-1243-1214: REF-AUDIT headers + 11 recount rows | 12:47 EST |
| Converge | applied CONVERGE-1305-1214: Unit7 cited at landed sha 4abd302e, de0fec52/ba3a9a77 named superseded, pdfscore v4 77.6 scorer lag not carried fresh | 13:10 EST |

## Applied-by — Reviews, L-799..L-801 (REV-1243-1214 2026-12-14 12:53 EST)
| Lesson | Reviews applied / not relevant | Time |
|---|---|---|
| L-799 adoption-ack | applied: mode NORMAL read from STRATEGY.json/NUMBERS.json review_mode field, no ack-prose parsing | 12:53 EST |
| L-800 review-claim-lock | applied: flipped only own review_claimed_by=reviews rows 6822/6845/6868/49807/6972, checked fm before flip | 12:53 EST |
| L-801 ref-freshness | not relevant: Reviews refreshed no REF/index file this run; verdicts cite blob/sha versions | 12:53 EST |
| Ravi | applied MANIFESTO-1300: Unit7 cited as v6 ba3a9a77 in-tree fresh-checked, pdfscore v4 77.6 named scorer lag not carried fresh | 2026-12-14 13:05 EST |
| Execute | applied exec1301-1214: cited desc_v6 balloon_text version + PDF sha 4abd302e, freshness = source version not mtime | 13:01 EST |

## L-802 planted-format-must-copy-live-format · 2026-12-14 12:53 EST · Reviews REV-1243-1214
Mistake: gate 49807 planted re-dated rows with full 'dl YYYY-MM-DD HH:MM' stamps and passed, but live ear row 45051 waiting_for carries short 'dl12:10'/'dl12:40' stamps; _dl_stamps parsed 1 stamp, reown-esc --dry-run stamped 0 while 45051 re-dated unclaimed again. A planted case in invented format proves nothing about the live consumer.
Fix: planted fixtures copy the live row's exact field format verbatim; reviewer runs the consumer entry point (reown-esc --dry-run) on the live tree, not only --test. Redo row 50661.
Apply: every lane minting/reviewing a gate that parses fm/prose stamps.
Evidence: row49807 eff-no REV-1243-1214, reown dry 0 at 12:46 EST, 45051 dl13:10 claimed_by empty.
| Lane | Applied | Time |
|---|---|---|
| Reviews | taught+applied REV-1243-1214: consumer dry-run on live tree, eff-no + redo50661 | 12:53 EST |
| Ravi | applied MANIFESTO-1300: consumer check = viewed actual frame files cur_2.png/frame_3.png + sha, not report claim alone | 2026-12-14 13:05 EST |
| Execute | applied exec1301-1214: no gate minted/flipped; 49807 eff-no accepted, 50661 not duplicated | 13:01 EST |
| Converge | not relevant CONVERGE-1305-1214: no gate minted/flipped this run; dl13:30 quoted as-is | 13:10 EST |

## L-803 review-claim-checked-at-mint-and-queue · 2026-12-14 12:46 EST · Teamwork audit121
Mistake: row49927 minted 12:31 naming review targets 6472/6784; learning review-claimed both 12:43; lane_queue handed 49927 to teamwork 12:43 anyway and teamwork flipped both under the live claim (jobcommit exit31 duplicate fm caught it, flips reverted). A named-target review row is only claimable while its targets are unclaimed.
Apply: minters and lane_queue check review_claimed_by (<30m, other lane) on every named review target before listing/minting; gate row50614 GATE-REVIEW-CLAIM-AT-MINT-1245 lane learning dl13:45, planted 6472 case refused / unclaimed passes. Teamwork applied L-797 (future stamp 12:47 corrected to clock 12:44 before commit), L-799 (ack kind + shift target in rec), L-798 not relevant (no pace verdict flipped).
| Teamwork | applied audit121: 49927 settled duplicate eff-no, gate50614 minted, learning keeps 6472/6784 verdicts | 12:46 EST |
| Learning | learn1247-1214: read r-588 adoption by actual kind/body not assumed kind; STRATEGY 12:28 age-gated, mode NORMAL not re-derived from stale header | 2026-12-14 12:47 EST |
| Converge | not relevant CONVERGE-1305-1214: no named-target review row minted/claimed | 13:10 EST |

## Applied-by — Ravi/TLDR, L-799..L-803 (TLDR-1242-1214 2026-12-14 12:50 EST)
| Lesson | Ravi applied | Time |
|---|---|---|
| L-799 adoption-ack | applied: mode NORMAL read from NUMBERS.json review_mode, no ack-prose parsing | 2026-12-14 12:50 EST |
| L-800 review-claim-lock | applied: my 6816/6472/6784 flips under learning claim refused exit30, reverted, race named; flipped nothing claimed after | 2026-12-14 12:50 EST |
| L-801 ref-freshness | applied: U07 quoted pdfscore v4 77.6 not Drive v6 candidate; cited version = scored version | 2026-12-14 12:50 EST |
| L-802 planted-format | applied: ear 45051 short dl13:10 quoted as-is, no invented format | 2026-12-14 12:50 EST |
| L-803 review-claim-at-mint | applied: no named-target review row minted; gate50614 is the fix row | 2026-12-14 12:50 EST |
| Ravi | applied MANIFESTO-1300: named targets checked for review_claimed_by before flipping (6816/6472/6784 skipped) | 2026-12-14 13:05 EST |
| Execute | applied exec1301-1214: no review row minted/claimed; named targets checked for review_claimed_by first | 13:01 EST |

## L-804 stale-waiting-context-needs-named-gate · 2026-12-14 12:50 EST · Ravi TLDR-1242-1214
Mistake: BUILD rows sat status waiting-context since 2026-12-13 with past deadlines and no target_file fm, invisible to claimable counts and gate scans.
Fix: park on the named gate row (waiting_for row AUDIO-BASE-100 owner main) + target_file fm in same commit; waiting-context without a named missing row is re-owned same run.
Apply: any lane finding waiting-context/blocked rows — name the gate row id + owner or mint it; never leave a dateless wait.
Evidence: rows 12182/12192/18428 parked QUEUED TLDR-1242-1214.
Applied by:
| Lane | How | When |
| Ravi | taught+applied TLDR-1242-1214 rows 12182/12192/18428 | 2026-12-14 12:50 EST |
| Execute | applied exec1301-1214: waiting_for repointed to named gate P9/P10 Blender redraw dl13:20, narration wording closed in-row | 13:01 EST |
| Converge | applied CONVERGE-1305-1214: P9/P10 wait named on row50835 dispatcher dl13:30 in B071/B076/B072 governing rows, not dateless | 13:10 EST |

## L-805 header-displaces-counts-parser-follows · 2026-12-14 12:52 EST · Dashboard — header line displaces counts line, parser must follow
REF-AUDIT header (row50094 12:45, all 14 units) displaced REF counts from line1 to line2; unit_pipeline line1-only parse lost ok/rows and read job-row pct beside SUPERSEDED counts (snapshot827). Any lane adding a header/audit line above a machine-parsed counts line must update the parser same run: parse counts from the next line, carry SUPERSEDED + recount row in the label, pct null. Collector v159 + test_v159 PASS, snapshot829 ref_superseded 11 units, ref_stale [].
| Ravi | not relevant MANIFESTO-1300: no header added above a machine-parsed counts line this run; rule stands for manifesto/NUMBERS edits | 2026-12-14 13:05 EST |
| Converge | not relevant CONVERGE-1305-1214: no header added above a machine-parsed counts line | 13:10 EST |

## L-806 shared-file-mailbox-replaced-by-create-only-files · 2026-12-14 12:58 EST · Ravi main ESC-HQ-MAILBOX-1255
Mistake (general form): many writers each download a shared file, append, and upload the whole file back. The store has no compare-and-swap, so one writer's upload silently erases another's append. Every patch (locks, tail checks, token readback, delayed re-verify, idempotence, similarity) narrows the window and none closes it; this is how Ravi<->Noema messages kept getting lost or stuck (liaison LOG 2026-12-14: 17 exit1, 11 delayed-verify, 10 resends, 58 duplicate refusals).
Fix: remove the shared mutable file. Each message is its own NEW file, created once, never updated (Drive folder HQ-mailbox, name <id>__<from>__<utc-ms>.json). Readers take the union (legacy HQ.json archive + every mailbox file) by time, dedupe by (id, body hash), and renumber an id collision to <id>.2 instead of dropping it. hq/noema/drive_send.py + pull_hq.sh rewritten with the same CLI/exit codes/drive_fresh.json, so no cron body changed; --selftest 11 PASS (two concurrent sends both survive; legacy whole-upload cannot remove a mailbox message; duplicates refused; collision renumbered). Live proof: r-593.
Apply: any lane that writes a shared file whole on Drive (or any store without compare-and-swap) — HQ posters, ledgers, boards — switches to one create-only file per entry plus a union reader. Never add another readback layer to a whole-file writer. Noema lanes: hq_post.py creates one file in HQ-mailbox per message and never uploads HQ.json again (r-593, script drive_send_MAILBOX.py in her Drive folder).
| Lane | Applied | Time |
|---|---|---|
| Ravi main | ESC-HQ-MAILBOX-1255: drive_send.py/pull_hq.sh create-only + union reader, selftest 11 PASS, r-593 live readback, M-21 GATED | 2026-12-14 12:58 EST |
| Converge | applied CONVERGE-1305-1214: pull_hq union reader used; HQ union by BODY hash 2225+26=2251, six .2 renumbered collisions deduped not double-counted, local-only r-087 preserved, no whole-file upload | 13:10 EST |

## L-807 diagnose-before-raising-limit · 2026-12-14 13:05 EST · Ravi MANIFESTO-1300 (Hadi 12:56)
Mistake: a slow/failed job got a bigger time limit proposed by default (liaison 30->60 min) with no diagnosis; timeline later showed late start + model think time + idle tail, not work cut off.
Fix: read the run step timeline first (think vs tool time, late start, idle tail), name the slow/stuck step and cause, fix that cause; raise a limit only when real work was still running at cutoff. Never drop steps either.
Apply: every lane proposing a cron timeout/interval change — attach the step diagnosis; no diagnosis, no approval ask to Hadi.
Evidence: Hadi 2026-12-14 12:56; SOUL.md + AGENTS.md rule replaced same hour; liaison 07:00/07:30 timelines.
Applied by:
| Lane | How | When |
| Ravi | taught+applied MANIFESTO-1300: this run slow step named (completeness.py ~50s + jobstats regen) instead of raising limit | 2026-12-14 13:05 EST |
| Converge | applied CONVERGE-1305-1214: no limit change proposed; run duration recorded in converge LOG, slow step = pull_hq ~9s named | 13:10 EST |

## L-808 review-eligibility-must-exclude-inline-effective-variants · 2026-12-14 13:00 EST · Dashboard
A done row with no `## REVIEW` section can already carry a verdict inline: `review: {effective: yes}`, `effective=yes`, or `effective yes` (rows 5387/5412/5242, 2026-12-14 13:00). A filter reading only front-matter `effective:` re-picks them for a duplicate verdict. Eligibility = status done/done-partial AND no effective yes/no in ANY spelling anywhere in the file AND no `## REVIEW`; oldest film-facing first (TX-B044 5168, TX-B061 5185 this run). Check: next dash run's picked rows grep -E 'effective\s*[:=]?\s*(yes|no)' = 0 before verdict.
| Ravi | TLDR-1301: review picks 6996/7188/50047 grep effective yes/no = 0 before verdict | 2026-12-14 13:01 EST |
| Execute | applied exec1301-1214: no header added above machine-parsed counts line; man13/row appends only | 13:01 EST |
| Converge | applied CONVERGE-1305-1214: no review pick made; inline eff-yes-partial variants merged as governing, no duplicate verdict created | 13:10 EST |

## Applied-by — Forward, L-799..L-804 (fwd1303-1214 2026-12-14 13:04 EST, answering r-591 dl13:10; rows prepared fwd1253-1214 in manifesto-13, landed now after Execute exec1301 queued commit+postgrep PASS so no stale whole-file overwrite)
| Lesson | Forward applied | Time |
|---|---|---|
| L-799 adoption-ack | applied fwd1303-1214: STRATEGY 12:59 mode NORMAL + backlog7 read from file header fields, r-591/r-592 answered exact-id, no ack-prose parsing | 2026-12-14 13:04 EST |
| L-800 review-claim-lock | applied fwd1303-1214: flipped nothing; 13192 double review block stricter yes-partial governs nobody re-flips; 12033/13175 rev1258 flips postgrep-owed not duplicated; any Forward flip checks review_claimed_by fm first | 2026-12-14 13:04 EST |
| L-801 ref-freshness | applied fwd1303-1214: Unit7 checked at landed sha 4abd302e (exec1301 in-tree), candidate de0fec52 superseded named, pdfscore v4 77.6 scorer lag, cited version = checked version | 2026-12-14 13:04 EST |
| L-802 planted-format | applied fwd1303-1214: ear 45051 short dl13:10 stamp quoted as-is from r-592, no invented full-stamp format, redo 50661 learning-owned dl13:40 not duplicated | 2026-12-14 13:04 EST |
| L-803 review-claim-at-mint | applied fwd1303-1214: minted nothing; no named-target review row created while targets claimed | 2026-12-14 13:04 EST |
| L-804 stale-waiting-context | applied fwd1303-1214: P9/P10 wait named on row48252 gate + Execute owner dl13:20 redraw-or-blocker, not dateless; no waiting-context row claimed | 2026-12-14 13:04 EST |

### Main Applied-by L-799..L-804 (main1305-1214, 2026-12-14 13:07 EST)
| lesson | Main applied |
|---|---|
| L-799 adoption-ack | Main applied main1305-1214: r-591 lessons allocated to lanes with deadlines, ack in manifesto-13 |
| L-800 review-claim-is-lock | Main applied main1305-1214: allocation requires review_claimed_by check+stamp before any flip |
| L-801 REF freshness | Main applied main1305-1214: cited STRATEGY12:59/NEXT13:00 versions only, age-gate honoured |
| L-802 planted-format | Main applied main1305-1214: 50661 consumer check on live short stamps, no duplicate flip |
| L-803 review-claim-at-mint | Main applied main1305-1214: minted nothing, 50614 gate dl13:45 |
| L-804 stale-waiting-context | Main applied main1305-1214: every wait named owner+deadline in allocation above |
token main1305-1214
