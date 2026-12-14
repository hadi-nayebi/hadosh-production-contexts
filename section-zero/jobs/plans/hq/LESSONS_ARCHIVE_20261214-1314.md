# LESSONS archive split 2026-12-14 13:14 EST (dispatcher row 50915 ESC-LESSONS-ROTATE-1310)

105 oldest sections moved verbatim from plans/hq/LESSONS.md; board was 383138B, rotated to 254717B (<=260000B). Lesson heading ids preserved across board+archive, duplicates none, next free L-809.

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

